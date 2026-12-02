"""Синтаксический анализ учебного языка по грамматике Lark."""

from pathlib import Path

from lark import Lark, UnexpectedInput, UnexpectedToken

GRAMMAR = Path(__file__).with_name("config.lark")
PARSER = Lark.open(str(GRAMMAR), parser="lalr", propagate_positions=True)


def parse(source):
    """Построить дерево или сообщить позицию синтаксической ошибки."""
    source = source.replace("\r\n", "\n").replace("\r", "\n")
    try:
        return PARSER.parse(source)
    except UnexpectedInput as error:
        if isinstance(error, UnexpectedToken) and error.token.type == "$END":
            line = source.count("\n") + 1
            column = len(source) - source.rfind("\n")
        else:
            line, column = error.line, error.column
        position = f"строка {line}, столбец {column}"
        raise ValueError(f"{position}: синтаксическая ошибка") from error
