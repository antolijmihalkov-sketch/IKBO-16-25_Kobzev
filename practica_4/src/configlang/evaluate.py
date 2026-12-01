"""Вычисление объявленных констант и постфиксных выражений."""

import json
import math
import operator

from .parser import error_at, parse


OPERATIONS = {
    "+": operator.add,
    "-": operator.sub,
    "*": operator.mul,
    "mod()": operator.mod,
}
OPERAND_COUNT = 2
RESULT_COUNT = 1


class Evaluator:
    """Хранить константы и вычислять значения одного документа."""

    def __init__(self, source):
        """Создать пустое окружение констант."""
        self.source = source
        self.constants = {}

    def error(self, node, message):
        """Указать позицию узла, вызвавшего ошибку."""
        return error_at(self.source, node.position, message)

    def check_number(self, node, value):
        """Проверить, что число представимо в JSON."""
        if isinstance(value, float) and not math.isfinite(value):
            message = "число выходит за диапазон вещественных чисел"
            raise self.error(node, message)
        return value

    def document(self, nodes):
        """Вычислить объявления по порядку и вернуть результат."""
        for declaration in nodes[:-1]:
            name, value = declaration.parts
            if name in self.constants:
                message = f"константа {name!r} уже объявлена"
                raise self.error(declaration, message)
            self.constants[name] = self.value(value)
        return self.value(nodes[-1])

    def value(self, node):
        """Вычислить литерал, ссылку, словарь или выражение."""
        if node.kind == "number":
            literal = node.parts[0]
            try:
                is_real = any(char in literal for char in ".eE")
                value = float(literal) if is_real else int(literal)
            except ValueError as error:
                message = "число выходит за допустимый диапазон"
                raise self.error(node, message) from error
            return self.check_number(node, value)
        if node.kind == "string":
            return json.loads(node.parts[0][1:])
        if node.kind == "dictionary":
            return self.dictionary(node)
        if node.kind == "reference":
            name = node.parts[0]
            if name not in self.constants:
                raise self.error(node, f"константа {name!r} ещё не объявлена")
            return self.constants[name]
        return self.expression(node)

    def dictionary(self, node):
        """Вычислить значения словаря и проверить уникальность ключей."""
        result = {}
        for pair in node.parts:
            name, value = pair.parts
            if name in result:
                raise self.error(pair, f"ключ {name!r} уже задан")
            result[name] = self.value(value)
        return result

    def expression(self, node):
        """Вычислить постфиксное выражение с помощью стека."""
        stack = []
        for item in node.parts:
            if item.kind == "operator":
                if len(stack) < OPERAND_COUNT:
                    raise self.error(item, "операции нужны два операнда")
                right = stack.pop()
                left = stack.pop()
                stack.append(self.calculate(item, left, right))
            else:
                stack.append(self.value(item))
        if len(stack) != RESULT_COUNT:
            message = "выражение должно давать ровно одно значение"
            raise self.error(node, message)
        return stack[0]

    def calculate(self, node, left, right):
        """Применить арифметическую операцию к двум числам."""
        operation = node.parts[0]
        number_types = (int, float)
        if not isinstance(left, number_types) or not isinstance(
            right, number_types
        ):
            message = f"операция {operation!r} принимает только числа"
            raise self.error(node, message)
        try:
            value = OPERATIONS[operation](left, right)
        except ZeroDivisionError as error:
            raise self.error(node, "остаток от деления на ноль") from error
        except OverflowError as error:
            message = "результат выходит за диапазон вещественных чисел"
            raise self.error(node, message) from error
        return self.check_number(node, value)


def evaluate(source):
    """Разобрать конфигурацию и вычислить её значение."""
    return Evaluator(source).document(parse(source))
