import json

import pytest

from shared.database import JsonList


def test_dado_una_lista_unicode_cuando_se_serializa_entonces_conserva_el_texto():
    serialized = JsonList().process_bind_param(["Ciencia de la Computación"], None)

    assert serialized == '["Ciencia de la Computación"]'


def test_dado_un_valor_nulo_cuando_se_serializa_entonces_se_guarda_como_lista_vacia():
    serialized = JsonList().process_bind_param(None, None)

    assert serialized == "[]"


def test_dado_json_de_lista_cuando_se_lee_entonces_se_devuelve_una_lista():
    result = JsonList().process_result_value('["Python", "SQL"]', None)

    assert result == ["Python", "SQL"]


@pytest.mark.parametrize("stored_value", [None, "", "{json inválido", '{"skill": "Python"}'])
def test_dado_un_valor_no_lista_cuando_se_lee_entonces_se_devuelve_lista_vacia(stored_value):
    result = JsonList().process_result_value(stored_value, None)

    assert result == []
