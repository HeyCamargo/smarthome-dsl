"""Ponte entre a interface JavaScript e o compilador SmartHomeDSL."""
import contextlib
import io
import json

from lexico import meu_lexicador
from sintatico import meu_parser, tabela_dispositivos, lista_erros
from main import gerar_python

ns = {}

def _cond_comandos(condicao, encontrados):
    if not isinstance(condicao, (tuple, list)) or not condicao:
        return
    if condicao[0] == 'CMP':
        if len(condicao) == 4 and condicao[1] == 'comando' and condicao[2] == '==' and isinstance(condicao[3], str):
            if condicao[3] not in encontrados:
                encontrados.append(condicao[3])
        return
    if len(condicao) >= 3:
        _cond_comandos(condicao[1], encontrados)
        _cond_comandos(condicao[2], encontrados)

def _etapa(erros):
    for erro in erros:
        if 'Léxico' in erro:
            return 'Léxico'
    for erro in erros:
        if 'Sintático' in erro:
            return 'Sintático'
    return 'Semântico' if erros else None

def compilar(texto):
    """Tokeniza, analisa, valida e gera Python; devolve um JSON estruturado."""
    global ns
    ns = {}
    tokens_saida = []
    erros_lexicos = []
    erros_sintaticos = []
    lista_erros.clear()
    tabela_dispositivos.clear()

    captura = io.StringIO()
    with contextlib.redirect_stdout(captura):
        meu_lexicador.lineno = 1
        meu_lexicador.input(texto)
        while True:
            token = meu_lexicador.token()
            if token is None:
                break
            tokens_saida.append({
                'tipo': token.type,
                'valor': str(token.value),
                'linha': token.lineno,
                'posicao': token.lexpos
            })
    erros_lexicos = [linha for linha in captura.getvalue().splitlines() if 'Erro Léxico' in linha]

    captura = io.StringIO()
    arvore = None
    with contextlib.redirect_stdout(captura):
        lista_erros.clear()
        tabela_dispositivos.clear()
        meu_lexicador.lineno = 1
        try:
            arvore = meu_parser.parse(texto, lexer=meu_lexicador)
        except Exception as exc:
            erros_sintaticos.append(f'Erro Sintático: não foi possível concluir a análise ({exc}).')
    erros_sintaticos.extend(linha for linha in captura.getvalue().splitlines() if 'Erro Sintático' in linha)
    erros_semanticos = list(lista_erros)

    erros = list(dict.fromkeys(erros_lexicos + erros_sintaticos + erros_semanticos))
    codigo = ''
    if arvore and not erros:
        captura = io.StringIO()
        with contextlib.redirect_stdout(captura):
            gerar_python(arvore)
        try:
            with open('resultado.py', encoding='utf-8') as arquivo:
                codigo = arquivo.read()
            ns = {}
            exec(codigo, ns)
        except Exception as exc:
            erros.append(f'Erro na geração de código: {exc}')
            ns = {}
            codigo = ''

    comandos = []
    for item in (arvore or []):
        if isinstance(item, (tuple, list)) and item and item[0] == 'REGRA_SE':
            _cond_comandos(item[1], comandos)

    return json.dumps({
        'tokens': tokens_saida,
        'ast': arvore or [],
        'erros': erros,
        'etapa_erro': _etapa(erros),
        'codigo': codigo,
        'comandos': comandos,
        'regras': sum(1 for item in (arvore or []) if isinstance(item, (tuple, list)) and item and item[0] == 'REGRA_SE'),
        'dispositivos': ns.get('dispositivos', {}) if not erros else {},
        'resumo': {
            'tokens': len(tokens_saida),
            'declaracoes': sum(1 for item in (arvore or []) if isinstance(item, (tuple, list)) and item and item[0] == 'DECLARACAO'),
            'regras': sum(1 for item in (arvore or []) if isinstance(item, (tuple, list)) and item and item[0] == 'REGRA_SE')
        }
    }, ensure_ascii=False)

def executar(entradas_json):
    """Executa as regras compiladas com os valores atuais dos sensores."""
    if 'avaliar_regras' not in ns:
        return json.dumps({'dispositivos': ns.get('dispositivos', {}), 'log': ['Nenhum programa válido foi compilado.']}, ensure_ascii=False)
    saida = io.StringIO()
    with contextlib.redirect_stdout(saida):
        ns['avaliar_regras'](json.loads(entradas_json))
    return json.dumps({
        'dispositivos': ns.get('dispositivos', {}),
        'log': saida.getvalue().splitlines()
    }, ensure_ascii=False)
