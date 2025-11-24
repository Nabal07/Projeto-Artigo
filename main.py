import numpy as np
import matplotlib.pyplot as plt
from matplotlib import colors
from matplotlib.widgets import Button
from matplotlib.animation import FuncAnimation
import random

# --- 1. CONFIGURAÇÕES ---
M, N = 100, 100 
Passos_Tempo = 2000

# Timers
tempos_queima_ref = {
    10: 2, 11: 4, 12: 6, 13: 8
}

# Probabilidade de Ignição
chance_ignicao = {
    10: 1, 11: 1, 12: 1, 13: 1
}

grade = None
timers = None
ani = None
simulacao_rodando = False
modo_atual = 'agua'
desenhando = False 

# --- 2. GERAR TERRENO ---
def gerar_terreno():
    nova_grade = np.zeros((M, N), dtype=int)
    novos_timers = np.zeros((M, N), dtype=int)
    r_matrix = np.random.rand(M, N)
    
    nova_grade[r_matrix < 0.30] = 10          
    nova_grade[(r_matrix >= 0.30) & (r_matrix < 0.60)] = 11 
    nova_grade[(r_matrix >= 0.60) & (r_matrix < 0.85)] = 12 
    nova_grade[r_matrix >= 0.85] = 13         
    
    return nova_grade, novos_timers

cmap = colors.ListedColormap(['blue', 'white', 'lawngreen', 'limegreen', 'forestgreen', 'darkgreen', 'red', 'black'])
bounds = [0, 1, 10, 11, 12, 13, 20, 30, 31]
norm = colors.BoundaryNorm(bounds, cmap.N)

fig, ax = plt.subplots(figsize=(8, 9.5)) 
plt.subplots_adjust(bottom=0.25)
ax.axis('off')

grade, timers = gerar_terreno()
img = ax.imshow(grade, cmap=cmap, norm=norm, interpolation='nearest')
titulo = ax.set_title("MODO ÁGUA: Clique e ARRASTE para desenhar rios", fontsize=14, color='blue', fontweight='bold')

def passo_simulacao(grade_atual, timers_atuais):
    nova_grade = grade_atual.copy()
    novos_timers = timers_atuais.copy()
    penalidade_diagonal = 0.6 
    
    for i in range(M):
        for j in range(N):
            estado = grade_atual[i, j]
            if estado == 30 or estado == 0: continue
            
            if estado == 20: 
                novos_timers[i, j] -= 1
                if novos_timers[i, j] <= 0: nova_grade[i, j] = 30
            
            elif 10 <= estado <= 13: 
                tem_vizinho_fogo_cardeal = False
                tem_vizinho_fogo_diagonal = False
                
                if i > 0 and grade_atual[i-1, j] == 20: tem_vizinho_fogo_cardeal = True
                elif i < M-1 and grade_atual[i+1, j] == 20: tem_vizinho_fogo_cardeal = True
                elif j > 0 and grade_atual[i, j-1] == 20: tem_vizinho_fogo_cardeal = True
                elif j < N-1 and grade_atual[i, j+1] == 20: tem_vizinho_fogo_cardeal = True
                
                if not tem_vizinho_fogo_cardeal:
                    if i > 0 and j > 0 and grade_atual[i-1, j-1] == 20: tem_vizinho_fogo_diagonal = True
                    elif i > 0 and j < N-1 and grade_atual[i-1, j+1] == 20: tem_vizinho_fogo_diagonal = True
                    elif i < M-1 and j > 0 and grade_atual[i+1, j-1] == 20: tem_vizinho_fogo_diagonal = True
                    elif i < M-1 and j < N-1 and grade_atual[i+1, j+1] == 20: tem_vizinho_fogo_diagonal = True

                if tem_vizinho_fogo_cardeal or tem_vizinho_fogo_diagonal:
                    chance_base = chance_ignicao[estado]
                    if not tem_vizinho_fogo_cardeal and tem_vizinho_fogo_diagonal:
                        chance_base *= penalidade_diagonal
                    
                    if random.random() < chance_base:
                        nova_grade[i, j] = 20
                        novos_timers[i, j] = tempos_queima_ref[estado]
    return nova_grade, novos_timers

def update(frame):
    global grade, timers, simulacao_rodando
    if not np.any(grade == 20) and frame > 1:
        titulo.set_text(f"FIM DA QUEIMADA! Tempo: {frame}")
        titulo.set_color('red')
        if ani: ani.event_source.stop()
        return img,

    img.set_data(grade)
    if frame % 5 == 0:
        titulo.set_text(f"Simulando... Tempo t={frame}")
    
    grade, timers = passo_simulacao(grade, timers)
    return img,

def aplicar_agua(lin, col):
    """Função auxiliar para desenhar água num ponto"""
    l_min, l_max = max(0, lin-1), min(M, lin+2)
    c_min, c_max = max(0, col-1), min(N, col+2)
    grade[l_min:l_max, c_min:c_max] = 0 
    img.set_data(grade)
    plt.draw()

def on_mouse_press(event):
    global desenhando, simulacao_rodando, ani, titulo
    
    if event.inaxes == ax and not simulacao_rodando:
        col = int(event.xdata)
        lin = int(event.ydata)
        
        if 0 <= lin < M and 0 <= col < N:
            if modo_atual == 'agua':
                desenhando = True
                aplicar_agua(lin, col)
            
            elif modo_atual == 'fogo':
                if grade[lin, col] != 0:
                    print(f"Fogo iniciado em: {lin}, {col}")
                    grade[lin, col] = 20
                    timers[lin, col] = tempos_queima_ref.get(grade[lin, col], 2)
                    simulacao_rodando = True
                    titulo.set_text("Simulação Iniciada...")
                    titulo.set_color('black')
                    ani = FuncAnimation(fig, update, frames=Passos_Tempo, interval=10, blit=False, repeat=False)
                    plt.draw()

def on_mouse_move(event):
    global desenhando
    # Se estiver desenhando (botão apertado) e mouse mover dentro do eixo
    if desenhando and modo_atual == 'agua' and event.inaxes == ax:
        col = int(event.xdata)
        lin = int(event.ydata)
        if 0 <= lin < M and 0 <= col < N:
            aplicar_agua(lin, col)

def on_mouse_release(event):
    global desenhando
    desenhando = False

# Conectando os TRÊS eventos do mouse
fig.canvas.mpl_connect('button_press_event', on_mouse_press)
fig.canvas.mpl_connect('motion_notify_event', on_mouse_move)
fig.canvas.mpl_connect('button_release_event', on_mouse_release)

# --- 6. BOTÕES ---
def set_modo_agua(event):
    global modo_atual
    if not simulacao_rodando:
        modo_atual = 'agua'
        titulo.set_text("MODO ÁGUA: Clique e ARRASTE para desenhar")
        titulo.set_color('blue')
        plt.draw()

def set_modo_fogo(event):
    global modo_atual
    if not simulacao_rodando:
        modo_atual = 'fogo'
        titulo.set_text("MODO FOGO: Clique para iniciar o incêndio")
        titulo.set_color('red')
        plt.draw()

def reiniciar(event):
    global grade, timers, ani, simulacao_rodando, modo_atual
    if ani and ani.event_source: ani.event_source.stop()
    simulacao_rodando = False
    modo_atual = 'agua'
    grade, timers = gerar_terreno()
    img.set_data(grade)
    titulo.set_text("MODO ÁGUA: Clique e ARRASTE para desenhar")
    titulo.set_color('blue')
    plt.draw()

ax_agua = plt.axes([0.15, 0.05, 0.2, 0.075])
btn_agua = Button(ax_agua, 'Água', color='lightblue', hovercolor='skyblue')
btn_agua.on_clicked(set_modo_agua)

ax_fogo = plt.axes([0.4, 0.05, 0.2, 0.075])
btn_fogo = Button(ax_fogo, 'Fogo', color='salmon', hovercolor='red')
btn_fogo.on_clicked(set_modo_fogo)

ax_reset = plt.axes([0.65, 0.05, 0.2, 0.075])
btn_reset = Button(ax_reset, 'Reiniciar')
btn_reset.on_clicked(reiniciar)

plt.show()