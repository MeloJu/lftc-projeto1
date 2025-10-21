# -*- coding: utf-8 -*-
"""
Trabalho de LFTC – Conversão de AFNε (Autômato Finito Não Determinístico com epsilon)
para AFN (sem transições epsilon).

O programa:
1. Lê um arquivo JSON com a descrição do automato (estados, alfabeto, transições...).
2. Calcula o fechamento epsilon (ε-fechamento) de cada estado.
3. Remove as transições epsilon, mantendo o comportamento do autômato.
4. Gera um novo automato convertido em JSON.
5. Cria imagens (.png) com os grafos do AFNε original e do AFN convertido.

Autor: Juan :)
"""

import json
from collections import defaultdict
import pydot  # biblioteca Python que usa o Graphviz para desenhar grafos


# ============================================================
# 🧩 1. Função epsilon_closure()
# ============================================================
def epsilon_closure(transicoes, estado):
    """
    Calcula o ε-fechamento de um estado.
    Isso significa: todos os estados que podem ser alcançados a partir de 'estado'
    usando apenas transições epsilon (sem consumir símbolos do alfabeto).

    - transicoes: dicionário de transições do automato.
    - estado: nome do estado inicial para o cálculo.
    """
    # Pilha (estrutura LIFO) para explorar os estados ligados por epsilon
    stack = [estado]

    # 'closure' guarda o conjunto de estados que pertencem ao fechamento
    closure = set([estado])

    # Enquanto ainda houver estados a explorar na pilha...
    while stack:
        atual = stack.pop()  # retira o último adicionado
        # Verifica se o estado atual tem transições com epsilon
        for prox in transicoes[atual].get("ε", []):
            # Se o destino ainda não foi visitado, adiciona
            if prox not in closure:
                closure.add(prox)
                stack.append(prox)

    return closure


# ============================================================
# 🧩 2. Função converter_afnde_para_afnd()
# ============================================================
def converter_afnde_para_afnd(automato):
    """
    Converte um AFNε (com epsilon) em AFN (sem epsilon).

    A ideia:
    - Para cada estado, calculamos o seu fechamento epsilon.
    - Depois, criamos novas transições sem usar epsilon.
    - Se algum estado do fechamento contiver um estado final,
      então o estado original também se torna final.
    """

    estados = automato["estados"]
    alfabeto = automato["alfabeto"]
    inicial = automato["inicial"]
    finais = set(automato["finais"])
    transicoes = automato["transicoes"]

    # Calcula o fechamento epsilon para cada estado do automato
    closures = {s: epsilon_closure(transicoes, s) for s in estados}

    # Usa defaultdict(dict) para criar um dicionário de transições automaticamente
    novo_transicoes = defaultdict(dict)
    novos_finais = set()

    # Percorre cada estado do automato
    for estado in estados:
        # Para cada símbolo do alfabeto (ex: 'a', 'b'...)
        for simbolo in alfabeto:
            destinos = set()

            # Para cada estado no fechamento de 'estado'
            for e in closures[estado]:
                # Se esse estado tiver uma transição com o símbolo atual,
                # adiciona todos os estados alcançados + seus fechamentos epsilon
                for prox in transicoes[e].get(simbolo, []):
                    destinos.update(closures[prox])

            # Só adiciona a transição se houver algum destino válido
            if destinos:
                novo_transicoes[estado][simbolo] = list(destinos)

        # Se algum estado do fechamento for final, o estado também é final
        if closures[estado] & finais:
            novos_finais.add(estado)

    # Retorna o novo automato convertido
    return {
        "estados": estados,
        "alfabeto": alfabeto,
        "inicial": inicial,
        "finais": list(novos_finais),
        "transicoes": novo_transicoes
    }


# ============================================================
# 🧩 3. Função gerar_grafo()
# ============================================================
def gerar_grafo(automato, nome_arquivo, titulo="Automato"):
    """
    Gera uma imagem PNG do automato usando Graphviz (via pydot).

    - automato: dicionário com os estados, transições, etc.
    - nome_arquivo: nome do arquivo PNG de saída.
    - titulo: título exibido no gráfico.
    """
    # Cria um grafo direcionado (da esquerda pra direita)
    graph = pydot.Dot(graph_type="digraph", rankdir="LR", label=titulo, fontsize="20")

    inicial = automato["inicial"]
    finais = set(automato["finais"])
    transicoes = automato["transicoes"]

    # === Criação dos nós (estados) ===
    for estado in automato["estados"]:
        if estado in finais:
            # Estados finais → círculo duplo e verde
            node = pydot.Node(estado, shape="doublecircle", style="filled", fillcolor="lightgreen")
        elif estado == inicial:
            # Estado inicial → azul claro
            node = pydot.Node(estado, shape="circle", style="filled", fillcolor="lightblue")
        else:
            node = pydot.Node(estado, shape="circle")

        graph.add_node(node)

    # Cria uma seta de início (sem origem real)
    graph.add_node(pydot.Node("start", shape="point"))
    graph.add_edge(pydot.Edge("start", inicial))

    # === Criação das transições (arestas) ===
    for origem, destinos_dict in transicoes.items():
        for simbolo, destinos in destinos_dict.items():
            # Substitui o caractere grego “ε” por “epsilon” para evitar erro no Windows
            label = simbolo.replace("ε", "epsilon")

            for destino in destinos:
                graph.add_edge(pydot.Edge(origem, destino, label=label))

    # Salva o gráfico como imagem PNG
    graph.write_png(nome_arquivo, encoding="utf-8")
    print(f"Grafo gerado: {nome_arquivo}")


# ============================================================
# 🧩 4. Programa principal (main)
# ============================================================
if __name__ == "__main__":
    # 1️⃣ Lê o automato original do arquivo JSON
    with open("afnde.json", "r", encoding="utf-8") as f:
        automato = json.load(f)

    # 2️⃣ Gera o grafo original (AFN com epsilon)
    gerar_grafo(
        {
            "estados": automato["estados"],
            "inicial": automato["inicial"],
            "finais": automato["finais"],
            "transicoes": automato["transicoes"]
        },
        "afnde_original.png",
        titulo="AFND com epsilon"
    )

    # 3️⃣ Converte o automato e gera o grafo convertido
    afnd = converter_afnde_para_afnd(automato)
    gerar_grafo(afnd, "afnd_convertido.png", titulo="AFND convertido (sem epsilon)")

    # 4️⃣ Salva o novo automato em JSON
    with open("afnd.json", "w", encoding="utf-8") as f:
        json.dump(afnd, f, indent=4, ensure_ascii=False)

    print("\nConversão concluída com sucesso! ✅")
    print("Arquivos gerados: afnde_original.png, afnd_convertido.png, afnd.json")
