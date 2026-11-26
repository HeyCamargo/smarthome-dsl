import ply.lex as lex

palavras_reservadas = {
    'DISPOSITIVO': 'DISPOSITIVO', 'TIPO': 'TIPO', 'EM': 'EM',
    'SE': 'SE', 'QUANDO': 'QUANDO', 'ENTAO': 'ENTAO', 'SENAO': 'SENAO',
    'E': 'E', 'OU': 'OU',
    'LIGAR': 'LIGAR', 'DESLIGAR': 'DESLIGAR', 'ALTERNAR': 'ALTERNAR',
    'NOTIFICAR': 'NOTIFICAR', 'COM': 'COM',
    # Tipos de dispositivos
    'SENSOR_TEMP': 'SENSOR_TEMP', 'SENSOR_PRESENCA': 'SENSOR_PRESENCA',
    'LAMPADA': 'LAMPADA', 'AR_CONDICIONADO': 'AR_CONDICIONADO',
    'ALARME': 'ALARME', 'FECHADURA': 'FECHADURA', 'CORTINA': 'CORTINA',
    'TV': 'TV', 'VENTILADOR': 'VENTILADOR',
    # Parâmetros
    'brilho': 'BRILHO', 'temperatura': 'TEMPERATURA', 'volume': 'VOLUME',
    'cor': 'COR', 'velocidade': 'VELOCIDADE'
}

tokens = ['ID', 'NUMERO', 'TEXTO', 'OP_REL', 'IGUAL', 'COMMA'] + sorted(set(palavras_reservadas.values()))

t_OP_REL = r'>=|<=|==|!=|>|<'
t_IGUAL = r'='
t_COMMA = r','
t_ignore = ' \t\r'
t_ignore_COMENTARIO = r'\#[^\n]*'

def t_ID(t):
    r'[a-zA-Z_][a-zA-Z0-9_]*'
    t.type = palavras_reservadas.get(t.value, 'ID')
    return t

def t_NUMERO(t):
    r'\d+(\.\d+)?'
    t.value = float(t.value) if '.' in t.value else int(t.value)
    return t

def t_TEXTO(t):
    r'\"[^\"]*\"'
    t.value = t.value[1:-1]
    return t

def t_newline(t):
    r'\n+'
    t.lexer.lineno += len(t.value)

def t_error(t):
    print(f"Erro Léxico (linha {t.lexer.lineno}): caractere estranho '{t.value[0]}'")
    t.lexer.skip(1)

meu_lexicador = lex.lex()
