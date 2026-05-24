from pplay.window import Window
from pplay.sprite import Sprite
from pplay.gameimage import GameImage
from time import time
import random
import os

# ========================
# Configurações iniciais
nivel_dificuldade = 2
onda_maxima = 3

# ========================
# Centraliza objetos na horizontal
def centralizar_horizontal(obj, y, janela):
    obj.set_position((janela.width - obj.width) / 2, y)

# ========================
# Salvar no ranking
def salvar_no_ranking(nome, onda):
    with open("ranking.txt", "a") as arquivo:
        arquivo.write(f"{nome.upper()} - Onda {onda}\n")

# ========================
# Mostrar ranking
def ranking(janela):
    fundo = GameImage("img/background.jpg")
    rank_img = GameImage("img/rank.png")
    centralizar_horizontal(rank_img, 50, janela)
    comandos = janela.get_keyboard()

    if os.path.exists("ranking.txt"):
        with open("ranking.txt", "r") as arquivo:
            linhas = arquivo.readlines()
        ultimos = linhas[-3:]
    else:
        ultimos = []

    while True:
        fundo.draw()
        rank_img.draw()

        janela.draw_text("Últimos 3 Jogadores:", 280, 150, 28, (255, 255, 255))

        if ultimos:
            for i, linha in enumerate(ultimos):
                janela.draw_text(linha.strip(), 320, 200 + i * 40, 26, (255, 255, 255))
        else:
            janela.draw_text("Sem dados ainda...", 300, 220, 26, (200, 200, 200))

        janela.draw_text("Pressione ESC para voltar", 270, 500, 22, (255, 255, 255))

        if comandos.key_pressed("esc"):
            return

        janela.update()

# ========================
# Tela de nome antes de começar
def tela_nome(janela):
    comandos = janela.get_keyboard()
    fundo = GameImage("img/background.jpg")

    nome = ""
    while True:
        fundo.draw()
        janela.draw_text("Digite seu nome (3 letras):", 250, 200, 32, (255, 255, 255))
        janela.draw_text(nome, 410, 270, 50, (0, 255, 0))
        janela.draw_text("Pressione ENTER para confirmar", 230, 500, 20, (255, 255, 255))

        janela.update()

        for letra in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
            if comandos.key_pressed(letra.lower()):
                if len(nome) < 3:
                    nome += letra

        if comandos.key_pressed("space") and nome:
            nome = nome[:-1]

        if comandos.key_pressed("enter") and len(nome) == 3:
            return nome

# ========================
# Tela do jogo principal
def jogar(janela):
    global nivel_dificuldade
    fundo = GameImage("img/background.jpg")
    comandos = janela.get_keyboard()

    nome = tela_nome(janela)

    onda_atual = 1

    # Player
    player = Sprite("img/spaceship.png")
    player.set_position(janela.width / 2 - player.width / 2, janela.height - 80)
    velocidade_player = 300
    player_vidas = 3
    player_invencivel = False
    tempo_invencivel_inicio = 0
    duracao_invencibilidade = 2.0

    # Tiros
    tiros_player = []
    tempo_ultimo_tiro_player = 0
    intervalo_tiro_player = 0.5
    velocidade_tiro_player = 400 + (nivel_dificuldade - 1) * 100

    # ========================
    # Função criar monstros
    def criar_monstros(onda):
        monstros = []
        num_monstros_por_linha = 8
        num_linhas_monstros = 3
        espacamento_x = 70
        espacamento_y = 60

        if onda % 2 == 1:
            imagem_monstro = "img/monster.png"
        else:
            imagem_monstro = "img/monsterpink.png"

        monstro_temp = Sprite(imagem_monstro)

        largura_total = num_monstros_por_linha * monstro_temp.width + (num_monstros_por_linha - 1) * (espacamento_x - monstro_temp.width)
        offset_x = (janela.width - largura_total) / 2

        for linha in range(num_linhas_monstros):
            for i in range(num_monstros_por_linha):
                monstro = Sprite(imagem_monstro)
                monstro.set_position(
                    offset_x + i * espacamento_x,
                    50 + linha * espacamento_y
                )
                monstros.append(monstro)

        return monstros, monstro_temp

    monstros, monstro_temp = criar_monstros(onda_atual)

    direcao_monstro = 1
    velocidade_monstro_base = 50 + (nivel_dificuldade - 1) * 20
    tiros_monstros = []

    tempo_ultimo_tiro_monstro = 0
    intervalo_base_tiro_monstro = 2.0
    intervalo_recarrega_monstro = intervalo_base_tiro_monstro
    velocidade_tiro_monstro = 250 + (nivel_dificuldade - 1) * 50

    tiro_monstro_image = "img/tiro_monstro.png"

    limite_esq_monstros = 0
    limite_dir_monstros = janela.width - monstro_temp.width

    while True:
        delta_time = janela.delta_time()
        fundo.draw()

        # Movimento do player
        if comandos.key_pressed("left"):
            player.x -= velocidade_player * delta_time
        if comandos.key_pressed("right"):
            player.x += velocidade_player * delta_time

        player.x = max(0, min(player.x, janela.width - player.width))

        # Disparo do player
        if comandos.key_pressed("space") and (time() - tempo_ultimo_tiro_player > intervalo_tiro_player):
            tiro = Sprite("img/tiro.png")
            tiro.set_position(player.x + player.width / 2 - tiro.width / 2, player.y)
            tiros_player.append(tiro)
            tempo_ultimo_tiro_player = time()

        # Atualiza tiros do player
        for tiro in tiros_player:
            tiro.y -= velocidade_tiro_player * delta_time
            tiro.draw()
        tiros_player = [tiro for tiro in tiros_player if tiro.y + tiro.height > 0]

        # Movimento dos monstros
        velocidade_monstro = velocidade_monstro_base + (onda_atual - 1) * 10

        for monstro in monstros:
            monstro.x += velocidade_monstro * direcao_monstro * delta_time

        inverter = False
        for monstro in monstros:
            if monstro.x < limite_esq_monstros or monstro.x + monstro.width > janela.width:
                inverter = True
                break

        if inverter:
            direcao_monstro *= -1
            for monstro in monstros:
                monstro.y += 15

        # Desenha monstros
        for monstro in monstros:
            monstro.draw()
            if monstro.y + monstro.height > player.y:
                salvar_no_ranking(nome, onda_atual)
                return

        # Tiros dos monstros
        if time() - tempo_ultimo_tiro_monstro > intervalo_recarrega_monstro and monstros:
            monstro_atirador = random.choice(monstros)
            tiro = Sprite(tiro_monstro_image)
            tiro.set_position(monstro_atirador.x + monstro_atirador.width / 2 - tiro.width / 2,
                              monstro_atirador.y + monstro_atirador.height)
            tiros_monstros.append(tiro)
            tempo_ultimo_tiro_monstro = time()
            intervalo_recarrega_monstro = intervalo_base_tiro_monstro + random.uniform(-0.5, 0.5) - (onda_atual - 1) * 0.1

        for tiro in tiros_monstros:
            tiro.y += velocidade_tiro_monstro * delta_time
            tiro.draw()
        tiros_monstros = [tiro for tiro in tiros_monstros if tiro.y < janela.height]

        # Colisão tiros player vs monstros
        for tiro in tiros_player[:]:
            for monstro in monstros[:]:
                if tiro.collided(monstro):
                    tiros_player.remove(tiro)
                    monstros.remove(monstro)
                    break

        # Colisão tiros monstros vs player
        if not player_invencivel:
            for tiro in tiros_monstros[:]:
                if tiro.collided(player):
                    tiros_monstros.remove(tiro)
                    player_vidas -= 1
                    player_invencivel = True
                    tempo_invencivel_inicio = time()
                    player.set_position(janela.width / 2 - player.width / 2, janela.height - 80)
                    break

        # Invencibilidade (pisca)
        if player_invencivel:
            if time() - tempo_invencivel_inicio < duracao_invencibilidade:
                if int(time() * 10) % 2 == 0:
                    player.draw()
            else:
                player_invencivel = False
                player.draw()
        else:
            player.draw()

        # Derrota
        if player_vidas <= 0:
            salvar_no_ranking(nome, onda_atual)
            return

        # Vitória da onda
        if len(monstros) == 0:
            if onda_atual == onda_maxima:
                salvar_no_ranking(nome, onda_atual)
                return
            else:
                onda_atual += 1
                monstros, monstro_temp = criar_monstros(onda_atual)
                direcao_monstro = 1

        # HUD
        janela.draw_text(f"Vidas: {player_vidas}", 10, 10, 20, (255, 255, 255))
        janela.draw_text(f"Onda: {onda_atual}/{onda_maxima}", 10, 35, 20, (255, 255, 255))

        if comandos.key_pressed("esc"):
            salvar_no_ranking(nome, onda_atual)
            return

        janela.update()

# ========================
# Telas de Menu

def dificuldade(janela):
    global nivel_dificuldade
    fundo = GameImage("img/background.jpg")
    mouse = janela.get_mouse()
    comandos = janela.get_keyboard()

    escolha = GameImage("img/escolhanivel.png")
    centralizar_horizontal(escolha, 55, janela)

    facil = GameImage("img/facil.png")
    centralizar_horizontal(facil, 180, janela)

    medio = GameImage("img/medio.png")
    centralizar_horizontal(medio, 270, janela)

    dificil = GameImage("img/dificil.png")
    centralizar_horizontal(dificil, 360, janela)

    while True:
        fundo.draw()

        if mouse.is_over_object(facil) and mouse.is_button_pressed(1):
            nivel_dificuldade = 1
        if mouse.is_over_object(medio) and mouse.is_button_pressed(1):
            nivel_dificuldade = 2
        if mouse.is_over_object(dificil) and mouse.is_button_pressed(1):
            nivel_dificuldade = 3

        if comandos.key_pressed("esc"):
            return

        escolha.draw()
        facil.draw()
        medio.draw()
        dificil.draw()

        janela.update()

def menu():
    janela = Window(900, 600)
    janela.set_title("Space Invaders")
    mouse = janela.get_mouse()

    fundo = GameImage("img/background.jpg")
    titulo = GameImage("img/titulo.png")
    centralizar_horizontal(titulo, 45, janela)

    botao_jogar = GameImage("img/jogar.png")
    centralizar_horizontal(botao_jogar, 160, janela)

    botao_dif = GameImage("img/dif.png")
    centralizar_horizontal(botao_dif, 240, janela)

    botao_rank = GameImage("img/rank.png")
    centralizar_horizontal(botao_rank, 320, janela)

    botao_sair = GameImage("img/sair.png")
    centralizar_horizontal(botao_sair, 400, janela)

    while True:
        if mouse.is_over_object(botao_jogar) and mouse.is_button_pressed(1):
            jogar(janela)

        if mouse.is_over_object(botao_dif) and mouse.is_button_pressed(1):
            dificuldade(janela)

        if mouse.is_over_object(botao_rank) and mouse.is_button_pressed(1):
            ranking(janela)

        if mouse.is_over_object(botao_sair) and mouse.is_button_pressed(1):
            janela.close()

        fundo.draw()
        titulo.draw()
        botao_jogar.draw()
        botao_dif.draw()
        botao_rank.draw()
        botao_sair.draw()
        janela.update()

# ========================
# Iniciar o jogo
menu()
