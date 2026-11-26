from lexico import meu_lexicador
from sintatico import meu_parser, tabela_dispositivos, lista_erros

codigo_dsl = """
DISPOSITIVO luz_sala TIPO LAMPADA
DISPOSITIVO temp_sala TIPO SENSOR_TEMP
DISPOSITIVO ar_sala TIPO AR_CONDICIONADO

SE comando == "luz azul" ENTAO LIGAR luz_sala COM cor = "azul" E brilho = 60
SE temp_sala > 25 ENTAO LIGAR ar_sala COM temperatura = 21 SENAO DESLIGAR ar_sala
"""

def _fmt(v):
    return f'"{v}"' if isinstance(v, str) else str(v)

def _cond(c):
    if c[0] == 'CMP':
        _, var, op, val = c
        if var == 'comando' and isinstance(val, str):
            return f"entradas.get('comando', '').strip().lower() {op} {val.lower()!r}"
        return f"entradas.get('{var}', 0) {op} {val!r}"
    return f"({_cond(c[1])} {'and' if c[0] == 'E' else 'or'} {_cond(c[2])})"

def _acao(a, ind):
    p = ' ' * ind
    t, d = a[0], a[1]
    if t == 'LIGAR':
        L = [f"{p}dispositivos['{d}']['estado'] = 'LIGADO'"]
        L += [f"{p}dispositivos['{d}']['parametros']['{k}'] = {v!r}" for k, v in a[2]]
        com = (' com ' + ', '.join(f'{k} = {_fmt(v)}' for k, v in a[2])) if a[2] else ''
        L.append(f"{p}print({('[AÇÃO] ' + d + ' LIGADO' + com)!r})")
        return L
    if t == 'DESLIGAR':
        return [f"{p}dispositivos['{d}']['estado'] = 'DESLIGADO'",
                f"{p}print({('[AÇÃO] ' + d + ' DESLIGADO')!r})"]
    if t == 'ALTERNAR':
        return [f"{p}dispositivos['{d}']['estado'] = 'DESLIGADO' if dispositivos['{d}']['estado'] == 'LIGADO' else 'LIGADO'",
                f"{p}print({('[AÇÃO] ' + d + ' alternado')!r})"]
    return [f"{p}print({('[NOTIFICAÇÃO] ' + d)!r})"]

def gerar_python(arvore_ast):
    if lista_erros:
        print("\n--- ERROS SEMÂNTICOS ENCONTRADOS ---")
        for err in lista_erros:
            print(f"- {err}")
        return

    print("Compilação concluída com sucesso! Gerando código Python...\n")
    iniciais, regras, n = [], [], 0
    for item in arvore_ast:
        if item[0] == 'ACAO':
            iniciais += _acao(item[1], 0)
        elif item[0] == 'REGRA_SE':
            n += 1
            regras += [f"    # Regra {n}", f"    if {_cond(item[1])}:"]
            for a in item[2]:
                regras += _acao(a, 8)
            if item[3]:
                regras.append("    else:")
                for a in item[3]:
                    regras += _acao(a, 8)

    linhas = ["# Código gerado automaticamente pela SmartHomeDSL", "",
              f"dispositivos = {tabela_dispositivos}", ""]
    if iniciais:
        linhas += ["# Ações iniciais"] + iniciais + [""]
    linhas.append("def avaliar_regras(entradas):")
    linhas += regras or ["    pass"]
    codigo_final = "\n".join(linhas) + "\n"

    with open("resultado.py", "w", encoding="utf-8") as f:
        f.write(codigo_final)
    print("--- CÓDIGO PYTHON GERADO ---")
    print(codigo_final)
    print("Arquivo 'resultado.py' criado com sucesso!")

if __name__ == "__main__":
    resultado_ast = meu_parser.parse(codigo_dsl, lexer=meu_lexicador)
    if resultado_ast:
        gerar_python(resultado_ast)
