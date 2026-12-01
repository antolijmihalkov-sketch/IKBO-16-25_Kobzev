"""Грамматика учебного языка и синтаксический разбор."""

from dataclasses import dataclass

import pyparsing as pp


NUMBER_PATTERN = (
    r"-?(?:\d+\.\d*|\.\d+|\d+)(?:[eE][-+]?\d+)?(?![\w.])"
)
STRING_PATTERN = (
    r'@"(?:[^"\\\x00-\x1f]|\\(?:["\\/bfnrt]|u[0-9a-fA-F]{4}))*"'
)


@dataclass(frozen=True)
class Node:
    """Узел дерева с позицией в исходном тексте."""

    kind: str
    position: int
    parts: tuple


def node(kind, pattern):
    """Преобразовать результат правила в узел дерева."""
    return pattern.copy().set_parse_action(
        lambda source, position, tokens: Node(kind, position, tuple(tokens))
    )


def build_grammar():
    """Описать рекурсивные правила учебного языка."""
    name = pp.Regex(r"[_a-z]+(?![\w])").set_name("имя")
    number = node("number", pp.Regex(NUMBER_PATTERN))
    string = node("string", pp.Regex(STRING_PATTERN))
    reference = node("reference", name)
    operator = node("operator", pp.Literal("mod()") | pp.one_of("+ - *"))

    value = pp.Forward()
    expression = pp.Forward()
    dictionary = pp.Forward()
    operand = number | string | dictionary | expression | operator | reference
    expression <<= node(
        "expression",
        pp.Suppress("?{") - pp.OneOrMore(operand) - pp.Suppress("}"),
    )

    pair = node("pair", name - pp.Suppress("=>") - value)
    dictionary <<= node(
        "dictionary",
        pp.Suppress("[")
        - pp.Opt(pp.DelimitedList(pair, allow_trailing_delim=True))
        - pp.Suppress("]"),
    )
    value <<= number | string | dictionary | expression
    declaration = node(
        "declaration",
        pp.Suppress(pp.Keyword("var")) - name - pp.Suppress("=") - value,
    )
    return pp.ZeroOrMore(declaration) + value


GRAMMAR = build_grammar().parse_with_tabs()


def error_at(source, position, message):
    """Добавить координаты к сообщению об ошибке."""
    line = pp.lineno(position, source)
    column = pp.col(position, source)
    return ValueError(f"строка {line}, столбец {column}: {message}")


def parse(source):
    """Разобрать документ целиком или сообщить позицию ошибки."""
    try:
        return list(GRAMMAR.parse_string(source, parse_all=True))
    except pp.ParseBaseException as error:
        at_end = error.loc >= len(source)
        found = "конец ввода" if at_end else repr(source[error.loc])
        message = f"синтаксическая ошибка, обнаружено {found}"
        raise error_at(source, error.loc, message) from error
