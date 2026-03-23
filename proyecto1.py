import tkinter as tk
import re

#interfaz
ventana = tk.Tk()
ventana.title("Validador de argumentos lógicos")
ventana.geometry("750x550")

# cuadro de instrucciones
instrucciones = (
    "Instrucciones:\n"
    "- Escribe las premisas separadas por comas (ejemplo: p and r, q).\n"
    "- Usa operadores: and, or, not, ->, <-->.\n"
    "- Escribe la conclusión en el cuadro correspondiente.\n"
    "- Las letras (p, q, r, etc.) se interpretan como proposiciones.\n"
    "- Todo debe estar separado por espacios (incorrecto: pand q, p->q).\n"
    "- No pongas dos proposiciones seguidas sin un operador (incorrecto: p p and q).\n"
    "- No pongas dos operadores seguidos (excepto el not). (incorrecto: p and and q).\n"
    "- Los conectores necesitan proposición a cada lado (incorrecto: p or ).\n"
    "- Todos los parentesis que se abren se tienen que cerrar.\n"
    "- Solo se permite una conclusión\n"
    "- Debe haber premisa/s y una conclusión (al menos con una primitiva)\n"
)
tk.Label(ventana, text=instrucciones, justify="left").pack()

tk.Label(ventana, text="Premisas (separadas por coma):").pack()
entrada_premisas = tk.Entry(ventana, width=80)
entrada_premisas.pack()

tk.Label(ventana, text="Conclusión:").pack()
entrada_conclusion = tk.Entry(ventana, width=80)
entrada_conclusion.pack()

frame = tk.Frame(ventana)
frame.pack(fill="both", expand=True)

scroll = tk.Scrollbar(frame)
scroll.pack(side="right", fill="y")

output_text = tk.Text(
    frame,
    font=("Courier", 12),  # un poco más grande
    yscrollcommand=scroll.set,
    wrap="none"  # importante para que no rompa la tabla
)

output_text.pack(fill="both", expand=True)
scroll.config(command=output_text.yview)

output_text.config(state="disabled")

def ejecutar():
    premisas = [p.strip() for p in entrada_premisas.get().split(",") if p.strip()]
    conclusion = entrada_conclusion.get().strip()
    
    # validar vacíos
    if not premisas or conclusion == "":
        output_text.config(state="normal")
        output_text.insert(tk.END, "Error: Debes escribir al menos una premisa y una conclusión\n")
        output_text.config(state="disabled")
        return

    # validar que haya al menos una primitiva (letra)
    todas = " ".join(premisas) + " " + conclusion
    if not re.search(r'\b[a-z]+\b', todas):
        output_text.config(state="normal")
        output_text.insert(tk.END, "Error: No hay proposiciones válidas (p, q, r...)\n")
        output_text.config(state="disabled")
        return

    output_text.config(state="normal")
    output_text.delete("1.0", tk.END)

    # print bien hecho
    def print_ui(*args, end="\n"):
        texto = " ".join(map(str, args)) + end
        output_text.insert(tk.END, texto)

    print = print_ui

    es_valido = True

    def espacios(len_header, len_text):
        ancho_col = len_header + 4
        espacioblanco = ancho_col - len_text
        espacio1 = ""
        espacio2 = ""
        if espacioblanco % 2 == 0:
            for i in range(espacioblanco//2):
                espacio1 += " "
                espacio2 += " "
        else:
            for i in range(espacioblanco//2):
                espacio1 += " "
            for i in range((espacioblanco//2)+1):
                espacio2 += " "   
        return espacio1, espacio2

    def reemplazar_implicacion(expr):
        expr = expr.strip()

        # Caso base: si no hay nada que reemplazar
        if '->' not in expr and '<-->' not in expr:
            return expr

        # 1. Resolver lo que esté dentro de paréntesis primero
        nueva = ""
        i = 0

        while i < len(expr):
            if expr[i] == "(":
                nivel = 1
                j = i + 1

                # Buscar dónde cierra ese paréntesis
                while nivel > 0:
                    if expr[j] == "(":
                        nivel += 1
                    elif expr[j] == ")":
                        nivel -= 1
                    j += 1

                # Procesar lo de adentro
                dentro = expr[i+1:j-1]
                dentro = reemplazar_implicacion(dentro)

                nueva += "(" + dentro + ")"
                i = j
            else:
                nueva += expr[i]
                i += 1

        expr = nueva

        # 2. Bicondicional <-->
        if '<-->' in expr:
            izquierda, derecha = expr.split('<-->')
            izquierda = izquierda.strip()
            derecha = derecha.strip()

            return f"(({izquierda}) and ({derecha})) or ((not ({izquierda})) and (not ({derecha})))"

        # 3. Implicación ->
        if '->' in expr:
            nivel = 0

            for i in range(len(expr)):
                if expr[i] == "(":
                    nivel += 1
                elif expr[i] == ")":
                    nivel -= 1
                elif expr[i:i+2] == "->" and nivel == 0:
                    izquierda = expr[:i].strip()
                    derecha = expr[i+2:].strip()

                    return f"(not ({izquierda})) or ({derecha})"

        return expr

    def evaluar(expresion):
        for letra in primitivas: 
            expresion = re.sub(r'\b' + letra + r'\b', str(valores[letra]), expresion)

        expresion = reemplazar_implicacion(expresion)

        try:
            return eval(expresion)
        except:
            return False

    operadores = {"and", "or", "not", "->", "<-->", "()"}

    primitivas_premisas = set()
    for p in premisas:
        for letra in re.findall(r'\b[a-z]+\b', p):
            if letra not in operadores:
                primitivas_premisas.add(letra)

    primitivas_conclusion = set()
    for letra in re.findall(r'\b[a-z]+\b', conclusion):
        if letra not in operadores and letra not in primitivas_premisas:
            primitivas_conclusion.add(letra)

    primitivas = sorted(list(primitivas_premisas | primitivas_conclusion))

    columnas = sorted(list(primitivas_premisas)) + sorted(list(primitivas_conclusion)) + premisas

    for col in columnas:
        espacio1, espacio2 = espacios(len(col), len(col))
        print(espacio1 + col + espacio2 + "|", end="")

    espacio1, espacio2 = espacios(len(conclusion), len(conclusion))
    print(espacio1 + conclusion + espacio2 + "|")

    print("-" * sum(len(col) + 4 + 1 for col in columnas + [conclusion]))

    n_filas = 2 ** len(primitivas)

    for i in range(n_filas):    

        binario = format(i, "b")

        while len(binario) < len(primitivas):
            binario = "0" + binario

        valores = {} 
        for j in range(len(primitivas)):
            valores[primitivas[j]] = binario[j] == "1"

        for p in primitivas:
            valor = "V" if valores[p] else "F"
            espacio1, espacio2 = espacios(len(p), 1)
            print(espacio1 + valor + espacio2 + "|", end="")

        valores_premisas = []

        for p in premisas:
            resultado = evaluar(p)
            valores_premisas.append(resultado)
            valor = "V" if resultado else "F"
            espacio1, espacio2 = espacios(len(p), 1)
            print(espacio1 + valor + espacio2 + "|", end="")

        resultado_conclusion = evaluar(conclusion)
        valor = "V" if resultado_conclusion else "F"
        espacio1, espacio2 = espacios(len(conclusion), 1)
        print(espacio1 + valor + espacio2 + "|", end="")

        es_critico = True
        for v in valores_premisas:
            if v == False:
                es_critico = False

        if es_critico:
            print(" renglon critico, "+ valor, end="")
            if valor == "F":
                es_valido = False

        print()

    print()

    if es_valido:
        print("El argumento es válido")
    else:
        print("El argumento es inválido")

    print()

    output_text.config(state="disabled")

boton = tk.Button(ventana, text="Generar tabla", command=ejecutar)
boton.pack()

ventana.mainloop()