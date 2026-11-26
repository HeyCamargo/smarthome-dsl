import ply.yacc as yacc
from lexico import tokens

tabela_dispositivos = {}
lista_erros = []

COMODOS = {'sala', 'quarto', 'cozinha', 'garagem', 'varanda'}
SENSORES = {'SENSOR_TEMP', 'SENSOR_PRESENCA'}
CORES = {'azul', 'rosa', 'vermelho', 'verde', 'amarelo', 'branco', 'roxo', 'laranja'}
# parametro: (tipos aceitos, minimo, maximo, tipo do valor)
PARAMS = {
    'brilho': ({'LAMPADA'}, 0, 100, 'num'),
    'cor': ({'LAMPADA'}, None, None, 'txt'),
    'temperatura': ({'AR_CONDICIONADO'}, 16, 30, 'num'),
    'volume': ({'ALARME', 'TV'}, 0, 100, 'num'),
    'velocidade': ({'VENTILADOR'}, 1, 3, 'num'),
}

precedence = (('left', 'OU'), ('left', 'E'))

def err(msg, linha):
    lista_erros.append(f"Erro Semântico (linha {linha}): {msg}")

# --- Programa ---
def p_programa(p):
    '''programa : lista_declaracoes'''
    p[0] = p[1]

def p_lista_varias(p):
    '''lista_declaracoes : declaracao lista_declaracoes'''
    p[0] = [p[1]] + p[2]

def p_lista_uma(p):
    '''lista_declaracoes : declaracao'''
    p[0] = [p[1]]

def p_declaracao_disp(p):
    '''declaracao : dec_dispositivo
                  | regra_condicional'''
    p[0] = p[1]

def p_declaracao_acao(p):
    '''declaracao : comando_acao'''
    p[0] = ('ACAO', p[1])

# --- Dispositivos ---
def p_dec_completo(p):
    '''dec_dispositivo : DISPOSITIVO ID TIPO tipo_aparelho
                       | DISPOSITIVO ID TIPO tipo_aparelho EM ID'''
    registrar(p[2], p[4], p[6] if len(p) == 7 else None, p.lineno(2))
    p[0] = ('DECLARACAO', p[2], p[4])

def p_dec_curto(p):
    '''dec_dispositivo : tipo_aparelho ID'''
    registrar(p[2], p[1], None, p.lineno(2))
    p[0] = ('DECLARACAO', p[2], p[1])

def registrar(nome, tipo, comodo, linha):
    if nome in tabela_dispositivos:
        err(f"o dispositivo '{nome}' já foi declarado!", linha)
        return
    if comodo and comodo not in COMODOS:
        err(f"o cômodo '{comodo}' não existe (use: {', '.join(sorted(COMODOS))})", linha)
    tabela_dispositivos[nome] = {"tipo": tipo, "estado": "DESLIGADO", "parametros": {}, "comodo": comodo}

def p_tipo_aparelho(p):
    '''tipo_aparelho : SENSOR_TEMP
                     | SENSOR_PRESENCA
                     | LAMPADA
                     | AR_CONDICIONADO
                     | ALARME
                     | FECHADURA
                     | CORTINA
                     | TV
                     | VENTILADOR'''
    p[0] = p[1]

# --- Regras ---
def p_regra_padrao(p):
    '''regra_condicional : palavra_se condicao entao_opcional acoes
                         | palavra_se condicao entao_opcional acoes SENAO acoes'''
    p[0] = ('REGRA_SE', p[2], p[4], p[6] if len(p) == 7 else [])

def p_regra_invertida(p):
    '''regra_condicional : comando_acao palavra_se condicao'''
    p[0] = ('REGRA_SE', p[3], [p[1]], [])

def p_palavra_se(p):
    '''palavra_se : SE
                  | QUANDO'''
    p[0] = p[1]

def p_entao_opcional(p):
    '''entao_opcional : ENTAO
                      | empty'''
    p[0] = p[1]

def p_empty(p):
    'empty :'
    pass

# --- Condições ---
def p_condicao_cmp(p):
    '''condicao : ID OP_REL valor'''
    n, linha = p[1], p.lineno(1)
    if n != 'comando':
        d = tabela_dispositivos.get(n)
        if not d:
            err(f"'{n}' não foi declarado!", linha)
        elif d['tipo'] not in SENSORES:
            err(f"'{n}' não é um sensor; só sensores e 'comando' podem ser lidos", linha)
        elif isinstance(p[3], str):
            err(f"o sensor '{n}' deve ser comparado com um número", linha)
    p[0] = ('CMP', n, p[2], p[3])

def p_condicao_e(p):
    '''condicao : condicao E condicao'''
    p[0] = ('E', p[1], p[3])

def p_condicao_ou(p):
    '''condicao : condicao OU condicao'''
    p[0] = ('OU', p[1], p[3])

# --- Ações ---
def p_acoes_varias(p):
    '''acoes : comando_acao COMMA acoes'''
    p[0] = [p[1]] + p[3]

def p_acoes_uma(p):
    '''acoes : comando_acao'''
    p[0] = [p[1]]

def checar_disp(nome, linha):
    d = tabela_dispositivos.get(nome)
    if not d:
        err(f"o dispositivo '{nome}' não foi declarado!", linha)
    elif d['tipo'] in SENSORES:
        err(f"'{nome}' é um sensor e não pode receber comandos!", linha)
    else:
        return d

def p_acao_ligar_params(p):
    '''comando_acao : LIGAR ID COM params'''
    d = checar_disp(p[2], p.lineno(2))
    if d:
        for k, v in p[4]:
            validar_param(d['tipo'], p[2], k, v, p.lineno(2))
    p[0] = ('LIGAR', p[2], p[4])

def p_acao_ligar(p):
    '''comando_acao : LIGAR ID'''
    checar_disp(p[2], p.lineno(2))
    p[0] = ('LIGAR', p[2], [])

def p_acao_desligar(p):
    '''comando_acao : DESLIGAR ID'''
    checar_disp(p[2], p.lineno(2))
    p[0] = ('DESLIGAR', p[2])

def p_acao_alternar(p):
    '''comando_acao : ALTERNAR ID'''
    checar_disp(p[2], p.lineno(2))
    p[0] = ('ALTERNAR', p[2])

def p_acao_notificar(p):
    '''comando_acao : NOTIFICAR TEXTO'''
    p[0] = ('NOTIFICAR', p[2])

def p_params_varios(p):
    '''params : param E params'''
    p[0] = [p[1]] + p[3]

def p_params_um(p):
    '''params : param'''
    p[0] = [p[1]]

def p_param(p):
    '''param : nome_parametro IGUAL valor'''
    p[0] = (p[1], p[3])

def validar_param(tipo, nome, k, v, linha):
    tipos, mn, mx, vt = PARAMS[k]
    if tipo not in tipos:
        err(f"o parâmetro '{k}' não é válido para {tipo} ('{nome}')", linha)
    elif vt == 'num' and not isinstance(v, (int, float)):
        err(f"o parâmetro '{k}' espera um número", linha)
    elif vt == 'txt' and not isinstance(v, str):
        err(f"o parâmetro '{k}' espera um texto entre aspas", linha)
    elif vt == 'num' and not (mn <= v <= mx):
        err(f"'{k}' deve estar entre {mn} e {mx} (recebeu {v})", linha)
    elif k == 'cor' and v not in CORES:
        err(f"cor '{v}' desconhecida (use: {', '.join(sorted(CORES))})", linha)

def p_nome_parametro(p):
    '''nome_parametro : BRILHO
                      | TEMPERATURA
                      | VOLUME
                      | COR
                      | VELOCIDADE'''
    p[0] = p[1]

def p_valor(p):
    '''valor : NUMERO
             | TEXTO'''
    p[0] = p[1]

def p_error(p):
    if p:
        print(f"Erro Sintático (linha {p.lineno}): símbolo inesperado '{p.value}'")
    else:
        print("Erro Sintático: fim de arquivo inesperado!")

meu_parser = yacc.yacc(debug=False, write_tables=False)
