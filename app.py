from flask import Flask, render_template, request, redirect # pyright: ignore[reportMissingImports]
from datetime import datetime
from urllib.parse import unquote
import json
import requests # pyright: ignore[reportMissingModuleSource]
import os

app = Flask(__name__)

WEBHOOK = "https://discord.com/api/webhooks/1484177574199431309/fzlq8xYXanoRzFoteZfBUSx_hFz4yL7MQBkFDPEclkU3B5JUAHppVKK11xY69_Clwqnl"


# =========================
# FUNÇÕES USUÁRIOS
# =========================

def carregar():
    try:
        with open("usuarios.json","r") as f:
            return json.load(f)
    except:
        return []

def salvar(data):
    with open("usuarios.json","w") as f:
        json.dump(data,f,indent=4)


# =========================
# AVISOS
# =========================

def carregar_avisos():
    try:
        with open("avisos.json","r") as f:
            return json.load(f)
    except:
        return []

def salvar_avisos(data):
    with open("avisos.json","w") as f:
        json.dump(data,f,indent=4)


# =========================
# MURAL
# =========================

def carregar_mural():
    try:
        with open("mural.json","r") as f:
            return json.load(f)
    except:
        return []

def salvar_mural(data):
    with open("mural.json","w") as f:
        json.dump(data,f,indent=4)


# =========================
# LOG DISCORD
# =========================

def log_discord(titulo,descricao,autor):

    agora = datetime.now()

    embed = {
        "title": titulo,
        "color": 3447003,
        "fields":[
            {"name":"👤 Responsável","value":str(autor),"inline":False},
            {"name":"📄 Detalhes","value":descricao,"inline":False},
            {"name":"📅 Data","value":agora.strftime("%d/%m/%Y"),"inline":True},
            {"name":"⏰ Hora","value":agora.strftime("%H:%M:%S"),"inline":True}
        ]
    }

    requests.post(WEBHOOK,json={"embeds":[embed]})


def log_login(nome):

    agora = datetime.now()

    embed = {
        "title":"✅ Entrou no Site",
        "color":5814783,
        "fields":[
            {"name":"👤 Usuário","value":nome,"inline":False},
            {"name":"📅 Data","value":agora.strftime("%d/%m/%Y"),"inline":True},
            {"name":"⏰ Hora","value":agora.strftime("%H:%M:%S"),"inline":True}
        ]
    }

    requests.post(WEBHOOK,json={"embeds":[embed]})


# =========================
# PÁGINA INICIAL
# =========================

@app.route("/")
def index():
    return render_template("index.html")


# =========================
# FORMULÁRIOS
# =========================

@app.route("/cadastro")
def pagina_cadastro():
    return render_template("cadastro.html")

@app.route("/login")
def pagina_login():
    return render_template("login.html")


# =========================
# REGISTRAR
# =========================

@app.route("/registrar",methods=["POST"])
def registrar():

    nome=request.form["nome"]
    telefone=request.form["telefone"]
    senha=request.form["senha"]

    usuarios=carregar()

    novo={
        "nome":nome,
        "telefone":telefone,
        "senha":senha,
        "aprovado":False,
        "cargo":"ALUNO",
        "membro_desde":datetime.now().strftime("%d/%m/%Y"),
        "ultima_visualizacao":"Nunca",
        "online":False
    }

    usuarios.append(novo)
    salvar(usuarios)

    log_discord("📩 Novo Cadastro",nome,"Sistema")

    return redirect("/aguardando")


# =========================
# LOGIN
# =========================

@app.route("/login",methods=["POST"])
def login():

    nome=request.form["nome"]
    senha=request.form["senha"]

    usuarios=carregar()

    for u in usuarios:

        if u["nome"]==nome and u["senha"]==senha:

            if not u["aprovado"]:
                return redirect("/nao_aprovado")

            u["online"]=True
            u["ultima_visualizacao"]=datetime.now().strftime("%d/%m/%Y %H:%M")

            salvar(usuarios)

            log_login(nome)

            return redirect(f"/painel?user={nome}")

    return redirect("/nao_encontrado")


# =========================
# PAINEL PRINCIPAL
# =========================

@app.route("/painel")
def painel():

    nome=request.args.get("user")

    usuarios=carregar()
    avisos=carregar_avisos()
    mural=carregar_mural()

    cargo="ALUNO"

    for u in usuarios:
        if u["nome"]==nome:
            cargo=u["cargo"]

    return render_template(
        "painel.html",
        nome=nome,
        cargo=cargo,
        avisos=avisos,
        mural=mural
    )


# =========================
# PÁGINA ALUNOS
# =========================

# =========================
# PÁGINA ALUNOS
# =========================

@app.route("/alunos")
def pagina_alunos():

    usuarios = carregar()

    alunos = [u for u in usuarios if u.get("aprovado")]

    alunos = sorted(alunos, key=lambda x: x["nome"].lower())

    hoje = datetime.now()

    for u in alunos:

        if "membro_desde" not in u:
            u["membro_desde"] = hoje.strftime("%d/%m/%Y")

        if "ultima_visualizacao" not in u:
            u["ultima_visualizacao"] = "Nunca"

        try:
            data = datetime.strptime(u["membro_desde"], "%d/%m/%Y")
            dias = (hoje - data).days
            u["tempo_site"] = f"{dias} dias"
        except:
            u["tempo_site"] = "Desconhecido"

    salvar(usuarios)

    user = request.args.get("user")

    return render_template("alunos.html", alunos=alunos, user=user)

# =========================
# PAINEL MASTER
# =========================

@app.route("/painel_master")
def painel_master():

    nome=request.args.get("user")

    usuarios=carregar()

    cargo="ALUNO"

    for u in usuarios:
        if u["nome"]==nome:
            cargo=u["cargo"]

    if cargo not in ["MASTER","DONO"]:
        return redirect(f"/painel?user={nome}")

    pendentes=[u for u in usuarios if not u["aprovado"]]

    return render_template(
        "painel_master.html",
        pendentes=pendentes,
        nome=nome
    )


# =========================
# PAINEL DONO
# =========================

@app.route("/painel_dono")
def painel_dono():

    nome=request.args.get("user")
    usuarios=carregar()

    return render_template(
        "painel_dono.html",
        usuarios=usuarios,
        nome=nome
    )


# =========================
# APROVAR
# =========================

@app.route("/aprovar/<nome>")
def aprovar(nome):

    nome=unquote(nome)
    user=request.args.get("user")

    usuarios=carregar()

    for u in usuarios:
        if u["nome"]==nome:
            u["aprovado"]=True

    salvar(usuarios)

    log_discord("✅ ALUNO APROVADO",nome,user)

    return redirect(f"/painel_master?user={user}")


# =========================
# REPROVAR
# =========================

@app.route("/reprovar/<nome>")
def reprovar(nome):

    nome=unquote(nome)
    user=request.args.get("user")

    usuarios=carregar()

    usuarios=[u for u in usuarios if u["nome"]!=nome]

    salvar(usuarios)

    log_discord("❌ ALUNO REPROVADO",nome,user)

    return redirect(f"/painel_master?user={user}")


# =========================
# EXPULSAR
# =========================

@app.route("/expulsar/<nome>")
def expulsar(nome):

    nome=unquote(nome)
    user=request.args.get("user")

    usuarios=carregar()

    usuarios=[u for u in usuarios if u["nome"]!=nome]

    salvar(usuarios)

    log_discord("🚫 ALUNO EXPULSO",nome,user)

    return redirect(f"/painel_dono?user={user}")


# =========================
# PROMOVER
# =========================

@app.route("/promover/<nome>")
def promover(nome):

    nome=unquote(nome)
    user=request.args.get("user")

    usuarios=carregar()

    for u in usuarios:
        if u["nome"]==nome:
            u["cargo"]="MASTER"

    salvar(usuarios)

    log_discord("⭐ PROMOVIDO",nome,user)

    return redirect(f"/painel_dono?user={user}")


# =========================
# REMOVER MASTER
# =========================

@app.route("/remover_master/<nome>")
def remover_master(nome):

    nome=unquote(nome)
    user=request.args.get("user")

    usuarios=carregar()

    for u in usuarios:
        if u["nome"]==nome:
            u["cargo"]="ALUNO"

    salvar(usuarios)

    log_discord("⬇️ MASTER REMOVIDO",nome,user)

    return redirect(f"/painel_dono?user={user}")


# =========================
# ENVIAR AVISO
# =========================

@app.route("/enviar_aviso")
def enviar_aviso():

    nome=request.args.get("user")

    usuarios=carregar()

    cargo="ALUNO"

    for u in usuarios:
        if u["nome"]==nome:
            cargo=u["cargo"]

    if cargo not in ["MASTER","DONO"]:
        return redirect(f"/painel?user={nome}")

    return render_template("enviar_aviso.html",nome=nome)


# =========================
# MANDAR AVISO
# =========================

@app.route("/mandar_aviso",methods=["POST"])
def mandar_aviso():

    texto=request.form["aviso"]
    user=request.args.get("user")

    avisos=carregar_avisos()

    avisos.insert(0,{
        "texto":texto,
        "data":datetime.now().strftime("%d/%m/%Y %H:%M")
    })

    salvar_avisos(avisos)

    log_discord("📢 NOVO AVISO",texto,user)

    return redirect(f"/painel?user={user}")


# =========================
# ENVIAR MENSAGEM MURAL
# =========================

@app.route("/enviar_mensagem",methods=["POST"])
def enviar_mensagem():

    texto=request.form["mensagem"]
    user=request.args.get("user")

    mural=carregar_mural()

    mural.insert(0,{
        "autor":user,
        "texto":texto
    })

    salvar_mural(mural)

    return redirect(f"/painel?user={user}")


# =========================
# STATUS
# =========================

@app.route("/aguardando")
def aguardando():
    return render_template("aguardando.html")

@app.route("/nao_encontrado")
def nao_encontrado():
    return render_template("nao_encontrado.html")

@app.route("/nao_aprovado")
def nao_aprovado():
    return render_template("nao_aprovado.html")


# =========================
# SERVIDOR
# =========================

# =========================
# AGENDAS
# =========================

@app.route("/agendas")
def agendas():

    nome = request.args.get("user")

    return render_template("agendas.html", nome=nome)

from datetime import datetime, timedelta

@app.route("/online_count")
def online_count():

    usuarios = carregar()
    agora = datetime.now()

    online = 0

    for u in usuarios:
        last = u.get("last_seen")

        if last:
            try:
                last = datetime.strptime(last, "%Y-%m-%d %H:%M:%S")

                if agora - last < timedelta(seconds=20):
                    online += 1
            except:
                pass

    return {"online": online}

@app.route("/ping_online")
def ping_online():

    nome = request.args.get("user")

    usuarios = carregar()

    for u in usuarios:
        if u["nome"] == nome:
            u["last_seen"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    salvar(usuarios)

    return {"status": "ok"}

# =========================
# LOGOUT
# =========================

@app.route("/logout")
def logout():

    nome = request.args.get("user")

    usuarios = carregar()

    for u in usuarios:
        if u["nome"] == nome:
            u["online"] = False
            u["last_seen"] = None

    salvar(usuarios)

    return redirect("/")

@app.route("/visitante")
def visitante():
    return render_template("visitante.html")

@app.route("/instagram")
def instagram():
    return render_template("instagram.html")

port=int(os.environ.get("PORT",80))

app.run(host="0.0.0.0",port=port)