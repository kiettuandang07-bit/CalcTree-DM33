from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional

from core.ast import Binary, Call, Const, Expr, Unary, Var


@dataclass
class Token:
    kind: str  # NUM, IDENT, OP, LPAREN, RPAREN, COMMA
    value: str
    pos: int


class ParseError(ValueError):
    def __init__(self, message: str, pos: int) -> None:
        super().__init__(f"{message} (at pos {pos})")
        self.pos = pos


FUNCTIONS = {"sin", "cos", "tan", "exp", "log", "sqrt"}


def tokenize(text: str) -> List[Token]:
    tokens: List[Token] = []
    i = 0
    n = len(text)
    while i < n:
        ch = text[i]
        if ch.isspace():
            i += 1
            continue
        if ch.isdigit() or (ch == "." and i + 1 < n and text[i + 1].isdigit()):
            start = i
            dot_count = 0
            while i < n and (text[i].isdigit() or text[i] == "."):
                if text[i] == ".":
                    dot_count += 1
                    if dot_count > 1:
                        raise ParseError("Invalid number format", i)
                i += 1
            tokens.append(Token("NUM", text[start:i], start))
            continue
        if ch.isalpha() or ch == "_":
            start = i
            while i < n and (text[i].isalnum() or text[i] == "_"):
                i += 1
            tokens.append(Token("IDENT", text[start:i], start))
            continue
        if ch in "+-*/^":
            tokens.append(Token("OP", ch, i))
            i += 1
            continue
        if ch == "(":
            tokens.append(Token("LPAREN", ch, i))
            i += 1
            continue
        if ch == ")":
            tokens.append(Token("RPAREN", ch, i))
            i += 1
            continue
        if ch == ",":
            tokens.append(Token("COMMA", ch, i))
            i += 1
            continue
        raise ParseError(f"Unexpected character '{ch}'", i)
    return tokens


class Parser:
    def __init__(self, tokens: List[Token], total_len: int) -> None:
        self.tokens = tokens
        self.total_len = total_len
        self.idx = 0

    def peek(self) -> Optional[Token]:
        if self.idx < len(self.tokens):
            return self.tokens[self.idx]
        return None

    def consume(self) -> Token:
        tok = self.tokens[self.idx]
        self.idx += 1
        return tok

    def parse(self) -> Expr:
        if not self.tokens:
            raise ParseError("Empty expression", 0)
        expr = self.parse_add_sub()
        extra = self.peek()
        if extra is not None:
            raise ParseError(f"Unexpected token '{extra.value}'", extra.pos)
        return expr

    def parse_add_sub(self) -> Expr:
        expr = self.parse_mul_div()
        while True:
            tok = self.peek()
            if tok and tok.kind == "OP" and tok.value in ("+", "-"):
                self.consume()
                right = self.parse_mul_div()
                expr = Binary(tok.value, expr, right)
            else:
                break
        return expr

    def parse_mul_div(self) -> Expr:
        expr = self.parse_unary()
        while True:
            tok = self.peek()
            if tok and tok.kind == "OP" and tok.value in ("*", "/"):
                self.consume()
                right = self.parse_unary()
                expr = Binary(tok.value, expr, right)
            else:
                break
        return expr

    def parse_unary(self) -> Expr:
        tok = self.peek()
        if tok and tok.kind == "OP" and tok.value in ("+", "-"):
            self.consume()
            child = self.parse_unary()
            return Unary(tok.value, child)
        return self.parse_power()

    def parse_power(self) -> Expr:
        base = self.parse_primary()
        tok = self.peek()
        if tok and tok.kind == "OP" and tok.value == "^":
            self.consume()
            exp = self.parse_unary()
            return Binary("^", base, exp)
        return base

    def parse_primary(self) -> Expr:
        tok = self.peek()
        if tok is None:
            raise ParseError("Unexpected end of expression", self.total_len)
        if tok.kind == "NUM":
            self.consume()
            return Const(float(tok.value))
        if tok.kind == "IDENT":
            self.consume()
            nxt = self.peek()
            if nxt and nxt.kind == "LPAREN":
                self.consume()
                arg = self.parse_add_sub()
                close = self.peek()
                if not close or close.kind != "RPAREN":
                    err_pos = close.pos if close else self.total_len
                    raise ParseError("Expected ')'", err_pos)
                self.consume()
                if tok.value not in FUNCTIONS:
                    raise ParseError(f"Unknown function '{tok.value}'", tok.pos)
                return Call(tok.value, arg)
            return Var(tok.value)
        if tok.kind == "LPAREN":
            self.consume()
            expr = self.parse_add_sub()
            close = self.peek()
            if not close or close.kind != "RPAREN":
                err_pos = close.pos if close else self.total_len
                raise ParseError("Expected ')'", err_pos)
            self.consume()
            return expr
        raise ParseError(f"Unexpected token '{tok.value}'", tok.pos)


def parse_expr(text: str) -> Expr:
    tokens = tokenize(text)
    return Parser(tokens, len(text)).parse()

def ast_to_postfix(expr: Expr) -> list[str]:
    if hasattr(expr, "value"):
        return [str(expr.value)]
    if hasattr(expr, "name"):
        return [str(expr.name)]
    if hasattr(expr, "left") and hasattr(expr, "right"):
        return ast_to_postfix(expr.left) + ast_to_postfix(expr.right) + [str(expr.op)]
    if hasattr(expr, "arg"):
        return ast_to_postfix(expr.arg) + [f"u{expr.op}" if expr.op == "-" else str(expr.op)]
    if hasattr(expr, "args"):
        out: list[str] = []
        for a in expr.args:
            out.extend(ast_to_postfix(a))
        out.append(str(getattr(expr, "func", "call")))
        return out
    return [str(expr)]