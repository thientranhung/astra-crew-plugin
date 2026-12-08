// gofuncs: per-function metrics for Go files (stdlib only, no network).
// Usage: gofuncs <repo-root>  (reads repo-relative .go paths on stdin, one per line)
// Prints one JSON array of {file,name,line,lines,params,cyclo,nested_closures,blank_calls,empty_err_checks}.
// cyclo counts branches in the whole body INCLUDING closures, so a handler that
// returns a func literal is not reported as complexity 1.
package main

import (
	"bufio"
	"encoding/json"
	"fmt"
	"go/ast"
	"go/parser"
	"go/token"
	"os"
	"path/filepath"
	"strings"
)

type fn struct {
	File           string `json:"file"`
	Name           string `json:"name"`
	Line           int    `json:"line"`
	Lines          int    `json:"lines"`
	Params         int    `json:"params"`
	Cyclo          int    `json:"cyclo"`
	Closures       int    `json:"nested_closures"`
	BlankCalls     int    `json:"blank_calls"`
	EmptyErrChecks int    `json:"empty_err_checks"`
}

func cyclo(n ast.Node) int {
	c := 1
	ast.Inspect(n, func(x ast.Node) bool {
		switch y := x.(type) {
		case *ast.IfStmt, *ast.ForStmt, *ast.RangeStmt:
			c++
		case *ast.CaseClause:
			if y.List != nil {
				c++
			}
		case *ast.CommClause:
			if y.Comm != nil {
				c++
			}
		case *ast.BinaryExpr:
			if y.Op == token.LAND || y.Op == token.LOR {
				c++
			}
		}
		return true
	})
	return c
}

func recvName(e ast.Expr) string {
	switch t := e.(type) {
	case *ast.StarExpr:
		return recvName(t.X)
	case *ast.Ident:
		return t.Name
	case *ast.IndexExpr:
		return recvName(t.X)
	case *ast.IndexListExpr:
		return recvName(t.X)
	}
	return "?"
}

func main() {
	if len(os.Args) < 2 {
		fmt.Fprintln(os.Stderr, "usage: gofuncs <repo-root> < paths")
		os.Exit(2)
	}
	root := os.Args[1]
	out := []fn{}
	sc := bufio.NewScanner(os.Stdin)
	sc.Buffer(make([]byte, 1<<20), 1<<20)
	for sc.Scan() {
		rel := strings.TrimSpace(sc.Text())
		if rel == "" {
			continue
		}
		fs := token.NewFileSet()
		f, err := parser.ParseFile(fs, filepath.Join(root, rel), nil, 0)
		if err != nil {
			continue
		}
		for _, d := range f.Decls {
			fd, ok := d.(*ast.FuncDecl)
			if !ok || fd.Body == nil {
				continue
			}
			name := fd.Name.Name
			if fd.Recv != nil && len(fd.Recv.List) > 0 {
				name = "(" + recvName(fd.Recv.List[0].Type) + ")." + name
			}
			np := 0
			for _, fl := range fd.Type.Params.List {
				if len(fl.Names) == 0 {
					np++
				} else {
					np += len(fl.Names)
				}
			}
			closures, blank, emptyErr := 0, 0, 0
			ast.Inspect(fd.Body, func(x ast.Node) bool {
				switch y := x.(type) {
				case *ast.FuncLit:
					closures++
				case *ast.IfStmt:
					if be, ok := y.Cond.(*ast.BinaryExpr); ok && be.Op == token.NEQ {
						if id, ok := be.X.(*ast.Ident); ok && strings.Contains(strings.ToLower(id.Name), "err") && len(y.Body.List) == 0 {
							emptyErr++
						}
					}
				case *ast.AssignStmt:
					all := true
					for _, l := range y.Lhs {
						if id, ok := l.(*ast.Ident); !ok || id.Name != "_" {
							all = false
						}
					}
					if all && len(y.Rhs) == 1 {
						if _, ok := y.Rhs[0].(*ast.CallExpr); ok {
							blank++
						}
					}
				}
				return true
			})
			s := fs.Position(fd.Pos()).Line
			e := fs.Position(fd.End()).Line
			out = append(out, fn{rel, name, s, e - s + 1, np, cyclo(fd.Body), closures, blank, emptyErr})
		}
	}
	b, _ := json.Marshal(out)
	fmt.Println(string(b))
}
