import base64
import hashlib
import hmac
import json
import os
from flask import Flask, Response, jsonify, request

app = Flask(__name__)

# Chave usada para assinar o progresso (garante que o estado não seja adulterado)
SECRET_KEY = os.environ.get("ENIGMA_SECRET", "camila-natal-6-anos-e-meio-secreto").encode("utf-8")

# ==============================================================================
# PERSONALIZAÇÃO DO PRESENTE FINAL (CONFIRA A DATA ABAIXO!)
# ==============================================================================
PRIZE_DATA = {
    "destinataria": "Camila",
    "valor": "R$ 2.000,00",
    "data_pix": "08/01/2026",  # <-- Confira se deseja manter 08/01/2026 ou alterar para 08/01/2027
    "tempo_juntos": "6 anos e meio",
    "titulo": "Cofre de Natal Desbloqueado!",
    "subtitulo": "Você acaba de desbloquear o seu presente de Natal:",
    "mensagem": (
        "Camila, eu me orgulho profundamente de tê-la em minha vida nos últimos 6 anos e meio. "
        "Cada conquista, risada e desafio ao seu lado faz tudo valer a pena. "
        "Este é apenas um pequeno gesto perto de tudo o que você merece. Feliz Natal, meu amor!"
    ),
}

# ==============================================================================
# 15 ENIGMAS DE CONHECIMENTOS GERAIS (NÍVEL MÉDIO E DIFÍCIL)
# ==============================================================================
QUESTIONS = [
    {
        "category": "Química",
        "difficulty": "Médio",
        "question": "Qual elemento químico possui o símbolo W na tabela periódica, herdado do mineral wolframita?",
        "options": ["Titânio", "Tungstênio", "Tálio", "Telúrio"],
        "answer": 1,
        "hint": "É o metal com o maior ponto de fusão entre os metais puros, muito usado em filamentos de lâmpadas.",
    },
    {
        "category": "História Contemporânea",
        "difficulty": "Médio",
        "question": "Em que ano ocorreu a queda do Muro de Berlim, marco simbólico do fim da Guerra Fria?",
        "options": ["1985", "1987", "1989", "1991"],
        "answer": 2,
        "hint": "Aconteceu em 9 de novembro, exatamente dois anos antes da dissolução oficial da União Soviética.",
    },
    {
        "category": "Geografia",
        "difficulty": "Médio",
        "question": "Qual estreito na Turquia separa a parte europeia da parte asiática da cidade de Istambul?",
        "options": ["Estreito de Gibraltar", "Estreito de Bósforo", "Estreito de Ormuz", "Estreito de Bering"],
        "answer": 1,
        "hint": "Ele liga o Mar Negro ao Mar de Mármara.",
    },
    {
        "category": "Astronomia",
        "difficulty": "Médio",
        "question": "Qual planeta do Sistema Solar tem um dia mais longo do que o seu próprio ano (sua rotação dura ~243 dias terrestres, enquanto sua órbita dura ~225)?",
        "options": ["Mercúrio", "Vênus", "Marte", "Netuno"],
        "answer": 1,
        "hint": "É o planeta mais quente do Sistema Solar e também o segundo mais próximo do Sol.",
    },
    {
        "category": "Literatura Brasileira",
        "difficulty": "Médio",
        "question": "Quem escreveu o romance 'Grande Sertão: Veredas' (1956), obra-prima protagonizada por Riobaldo e Diadorim?",
        "options": ["Graciliano Ramos", "Jorge Amado", "João Guimarães Rosa", "Érico Veríssimo"],
        "answer": 2,
        "hint": "Autor mineiro famoso por criar neologismos e explorar o sertão de Minas Gerais.",
    },
    {
        "category": "História da Arte",
        "difficulty": "Médio",
        "question": "Qual pintor pós-impressionista holandês criou a célebre tela 'A Noite Estrelada' em 1889?",
        "options": ["Claude Monet", "Paul Cézanne", "Johannes Vermeer", "Vincent van Gogh"],
        "answer": 3,
        "hint": "Pintou a obra enquanto estava internado em Saint-Rémy-de-Provence, na França.",
    },
    {
        "category": "Biologia",
        "difficulty": "Difícil",
        "question": "Qual vitamina, essencial para a coagulação sanguínea, recebeu esse nome em referência à palavra alemã 'Koagulation'?",
        "options": ["Vitamina D", "Vitamina E", "Vitamina K", "Vitamina B12"],
        "answer": 2,
        "hint": "A inicial escolhida vem exatamente da primeira letra da palavra alemã citada.",
    },
    {
        "category": "História do Brasil",
        "difficulty": "Difícil",
        "question": "Qual acordo assinado em 1750 entre Portugal e Espanha redefiniu os limites da América do Sul pelo princípio do 'uti possidetis', substituindo o Tratado de Tordesilhas?",
        "options": ["Tratado de Utrecht", "Tratado de Madri", "Tratado de Methuen", "Tratado de Badajoz"],
        "answer": 1,
        "hint": "Leva o nome da capital espanhola e teve forte articulação do diplomata Alexandre de Gusmão.",
    },
    {
        "category": "Física",
        "difficulty": "Difícil",
        "question": "Qual físico alemão formulou em 1927 o Princípio da Incerteza, estabelecendo um limite fundamental para medir simultaneamente posição e momento de uma partícula?",
        "options": ["Niels Bohr", "Max Planck", "Werner Heisenberg", "Erwin Schrödinger"],
        "answer": 2,
        "hint": "Seu sobrenome também ficou famoso na cultura pop como codinome do protagonista da série Breaking Bad.",
    },
    {
        "category": "Música Brasileira",
        "difficulty": "Difícil",
        "question": "Qual álbum coletivo lançado em 1968 — reunindo Caetano Veloso, Gilberto Gil, Gal Costa, Os Mutantes, Nara Leão e Tom Zé — é considerado o disco-manifesto do Tropicalismo?",
        "options": [
            "Clube da Esquina",
            "Tropicália ou Panis et Circencis",
            "Acabou Chorare",
            "Construção",
        ],
        "answer": 1,
        "hint": "Seu título combina o nome do movimento com uma expressão em latim que significa 'Pão e Circo'.",
    },
    {
        "category": "Geografia Mundial",
        "difficulty": "Difícil",
        "question": "Qual rio europeu atravessa dez países — o maior número do mundo — passando por nações como Alemanha, Áustria, Hungria e Sérvia?",
        "options": ["Rio Reno", "Rio Elba", "Rio Danúbio", "Rio Volga"],
        "answer": 2,
        "hint": "Ele banha quatro capitais europeias: Viena, Bratislava, Budapeste e Belgrado.",
    },
    {
        "category": "Matemática",
        "difficulty": "Médio",
        "question": "Na sequência de Fibonacci (1, 1, 2, 3, 5, 8, 13, 21...), a divisão entre dois termos consecutivos aproxima-se cada vez mais de qual constante matemática?",
        "options": ["Número de Euler (e)", "Pi (π)", "Razão Áurea (φ)", "Constante de Planck"],
        "answer": 2,
        "hint": "Também chamada de 'proporção divina', vale aproximadamente 1,618.",
    },
    {
        "category": "História Antiga",
        "difficulty": "Difícil",
        "question": "Qual imperador romano promulgou, junto a Licínio, o Édito de Milão em 313 d.C., garantindo liberdade religiosa aos cristãos no Império?",
        "options": ["Marco Aurélio", "Constantino", "Diocleciano", "Adriano"],
        "answer": 1,
        "hint": "Mais tarde, ele transferiu a capital imperial para Bizâncio, rebatizada em sua homenagem.",
    },
    {
        "category": "Literatura Mundial",
        "difficulty": "Médio",
        "question": "Qual escritor britânico criou conceitos como 'Grande Irmão' (Big Brother) e 'Novilíngua' no romance distópico '1984'?",
        "options": ["Aldous Huxley", "Ray Bradbury", "H. G. Wells", "George Orwell"],
        "answer": 3,
        "hint": "O mesmo autor também escreveu a fábula política 'A Revolução dos Bichos'.",
    },
    {
        "category": "História da Ciência",
        "difficulty": "Difícil",
        "question": "Para abrir o último selo: qual cientista britânica produziu a famosa 'Fotografia 51' por difração de raios X (1952), peça-chave para desvendar a dupla hélice do DNA?",
        "options": ["Marie Curie", "Rosalind Franklin", "Ada Lovelace", "Dorothy Hodgkin"],
        "answer": 1,
        "hint": "Seu trabalho no King's College de Londres foi decisivo para Watson e Crick proporem o modelo do DNA.",
    },
]


def sign_state(state: dict) -> str:
    payload = base64.urlsafe_b64encode(
        json.dumps(state, separators=(",", ":")).encode("utf-8")
    ).decode("utf-8")
    sig = hmac.new(SECRET_KEY, payload.encode("utf-8"), hashlib.sha256).hexdigest()
    return f"{payload}.{sig}"


def verify_state(token: str):
    if not token or "." not in token:
        return None
    try:
        payload, sig = token.split(".", 1)
        expected = hmac.new(SECRET_KEY, payload.encode("utf-8"), hashlib.sha256).hexdigest()
        if not hmac.compare_digest(sig, expected):
            return None
        data = json.loads(base64.urlsafe_b64decode(payload.encode("utf-8")).decode("utf-8"))
        if not isinstance(data.get("step"), int):
            return None
        return data
    except Exception:
        return None


def public_question(step: int) -> dict:
    q = QUESTIONS[step]
    return {
        "step": step,
        "number": step + 1,
        "total": len(QUESTIONS),
        "category": q["category"],
        "difficulty": q["difficulty"],
        "question": q["question"],
        "options": q["options"],
    }


@app.route("/")
def home():
    return Response(HTML_PAGE, mimetype="text/html; charset=utf-8")


@app.route("/api/start", methods=["POST"])
def api_start():
    state = {"step": 0, "first_try": 0, "had_wrong": False}
    return jsonify({
        "token": sign_state(state),
        "finished": False,
        "question": public_question(0),
    })


@app.route("/api/resume", methods=["POST"])
def api_resume():
    body = request.get_json(silent=True) or {}
    state = verify_state(body.get("token", ""))
    if not state:
        return jsonify({"valid": False}), 200

    step = state["step"]
    if step >= len(QUESTIONS):
        return jsonify({
            "valid": True,
            "finished": True,
            "first_try": state.get("first_try", 0),
            "total": len(QUESTIONS),
            "prize": PRIZE_DATA,
        })

    return jsonify({
        "valid": True,
        "finished": False,
        "question": public_question(step),
    })


@app.route("/api/answer", methods=["POST"])
def api_answer():
    body = request.get_json(silent=True) or {}
    state = verify_state(body.get("token", ""))
    choice = body.get("choice")

    if not state or not isinstance(choice, int):
        return jsonify({"error": "Sessão inválida. Reinicie o enigma."}), 400

    step = state["step"]
    if step >= len(QUESTIONS):
        return jsonify({
            "correct": True,
            "finished": True,
            "token": sign_state(state),
            "first_try": state.get("first_try", 0),
            "total": len(QUESTIONS),
            "prize": PRIZE_DATA,
        })

    current_q = QUESTIONS[step]
    if choice == current_q["answer"]:
        first_try = state.get("first_try", 0) + (0 if state.get("had_wrong") else 1)
        next_step = step + 1
        new_state = {"step": next_step, "first_try": first_try, "had_wrong": False}
        new_token = sign_state(new_state)

        if next_step >= len(QUESTIONS):
            return jsonify({
                "correct": True,
                "finished": True,
                "token": new_token,
                "first_try": first_try,
                "total": len(QUESTIONS),
                "prize": PRIZE_DATA,
            })

        return jsonify({
            "correct": True,
            "finished": False,
            "token": new_token,
            "next_question": public_question(next_step),
        })

    # Resposta incorreta: mantém na mesma etapa e devolve uma dica para não travar a experiência
    new_state = {"step": step, "first_try": state.get("first_try", 0), "had_wrong": True}
    return jsonify({
        "correct": False,
        "token": sign_state(new_state),
        "hint": current_q["hint"],
    })


HTML_PAGE = r"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Enigma de Natal para Camila ✨</title>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,600;0,700;1,600&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap" rel="stylesheet" />
  <style>
    :root {
      --bg-1: #061812;
      --bg-2: #0c2c21;
      --card: rgba(11, 35, 27, 0.88);
      --border: rgba(243, 200, 114, 0.28);
      --gold: #f3c872;
      --gold-strong: #ffd98e;
      --crimson: #b92b3a;
      --text: #fbf6eb;
      --muted: #c7d4cd;
      --success: #34d399;
      --error: #fb7185;
    }

    * { box-sizing: border-box; margin: 0; padding: 0; }

    body {
      min-height: 100vh;
      font-family: "Plus Jakarta Sans", system-ui, -apple-system, sans-serif;
      color: var(--text);
      background: radial-gradient(circle at top, #134131 0%, var(--bg-2) 45%, var(--bg-1) 100%);
      display: flex;
      align-items: center;
      justify-content: center;
      padding: 20px;
      overflow-x: hidden;
      position: relative;
    }

    #snow-canvas {
      position: fixed;
      inset: 0;
      pointer-events: none;
      z-index: 0;
    }

    .wrapper {
      position: relative;
      z-index: 1;
      width: 100%;
      max-width: 660px;
    }

    .card {
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 24px;
      padding: 36px 30px;
      box-shadow: 0 25px 60px rgba(0, 0, 0, 0.55), inset 0 1px 0 rgba(255, 255, 255, 0.08);
      backdrop-filter: blur(14px);
      animation: fadeUp 0.5s ease;
    }

    @keyframes fadeUp {
      from { opacity: 0; transform: translateY(14px); }
      to { opacity: 1; transform: translateY(0); }
    }

    .badge-top {
      display: inline-flex;
      align-items: center;
      gap: 8px;
      font-size: 0.78rem;
      font-weight: 700;
      letter-spacing: 0.08em;
      text-transform: uppercase;
      color: var(--gold);
      background: rgba(243, 200, 114, 0.12);
      border: 1px solid rgba(243, 200, 114, 0.3);
      padding: 6px 14px;
      border-radius: 999px;
      margin-bottom: 18px;
    }

    h1, h2 {
      font-family: "Cormorant Garamond", Georgia, serif;
      font-weight: 700;
      line-height: 1.18;
    }

    h1 {
      font-size: clamp(2rem, 5vw, 2.7rem);
      color: var(--gold-strong);
      margin-bottom: 14px;
    }

    .subtitle {
      color: var(--muted);
      font-size: 1rem;
      line-height: 1.65;
      margin-bottom: 26px;
    }

    .btn-primary {
      width: 100%;
      border: none;
      border-radius: 14px;
      padding: 16px 24px;
      font-size: 1rem;
      font-weight: 700;
      cursor: pointer;
      color: #1c1406;
      background: linear-gradient(135deg, #f7d68d 0%, #e0a944 100%);
      box-shadow: 0 10px 26px rgba(224, 169, 68, 0.3);
      transition: transform 0.18s ease, box-shadow 0.18s ease;
    }

    .btn-primary:hover {
      transform: translateY(-2px);
      box-shadow: 0 14px 30px rgba(224, 169, 68, 0.42);
    }

    .btn-primary:active { transform: translateY(0); }

    .btn-ghost {
      margin-top: 16px;
      background: transparent;
      border: 1px solid rgba(243, 200, 114, 0.35);
      color: var(--gold);
      border-radius: 12px;
      padding: 11px 18px;
      font-size: 0.9rem;
      font-weight: 600;
      cursor: pointer;
      transition: background 0.2s ease;
    }

    .btn-ghost:hover { background: rgba(243, 200, 114, 0.1); }

    .progress-head {
      display: flex;
      justify-content: space-between;
      align-items: center;
      font-size: 0.86rem;
      color: var(--muted);
      margin-bottom: 10px;
    }

    .progress-track {
      width: 100%;
      height: 8px;
      background: rgba(255, 255, 255, 0.1);
      border-radius: 999px;
      overflow: hidden;
      margin-bottom: 22px;
    }

    .progress-fill {
      height: 100%;
      width: 0%;
      background: linear-gradient(90deg, #e0a944, #ffe09b);
      border-radius: 999px;
      transition: width 0.4s ease;
    }

    .meta-row {
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
      margin-bottom: 14px;
    }

    .pill {
      font-size: 0.75rem;
      font-weight: 600;
      padding: 4px 11px;
      border-radius: 999px;
      background: rgba(255, 255, 255, 0.08);
      color: var(--gold);
      border: 1px solid rgba(255, 255, 255, 0.12);
    }

    .pill.hard {
      color: #fda4af;
      background: rgba(185, 43, 58, 0.22);
      border-color: rgba(253, 164, 175, 0.3);
    }

    .question-text {
      font-size: 1.2rem;
      font-weight: 600;
      line-height: 1.5;
      margin-bottom: 22px;
      color: #ffffff;
    }

    .options {
      display: grid;
      gap: 12px;
    }

    .option-btn {
      width: 100%;
      text-align: left;
      display: flex;
      align-items: center;
      gap: 14px;
      padding: 15px 16px;
      border-radius: 14px;
      border: 1px solid rgba(255, 255, 255, 0.14);
      background: rgba(255, 255, 255, 0.04);
      color: var(--text);
      font-size: 0.98rem;
      font-weight: 500;
      cursor: pointer;
      transition: all 0.18s ease;
    }

    .option-btn:hover:not(:disabled) {
      border-color: var(--gold);
      background: rgba(243, 200, 114, 0.1);
      transform: translateX(3px);
    }

    .option-btn:disabled { cursor: default; opacity: 0.85; }

    .option-btn.correct {
      border-color: var(--success);
      background: rgba(52, 211, 153, 0.18);
    }

    .option-btn.wrong {
      border-color: var(--error);
      background: rgba(251, 113, 133, 0.16);
      animation: shake 0.32s ease;
    }

    @keyframes shake {
      0%, 100% { transform: translateX(0); }
      25% { transform: translateX(-6px); }
      75% { transform: translateX(6px); }
    }

    .letter {
      flex-shrink: 0;
      width: 30px;
      height: 30px;
      border-radius: 8px;
      display: grid;
      place-items: center;
      font-weight: 700;
      font-size: 0.85rem;
      background: rgba(243, 200, 114, 0.16);
      color: var(--gold);
    }

    .hint-box {
      margin-top: 18px;
      padding: 14px 16px;
      border-radius: 12px;
      background: rgba(243, 200, 114, 0.1);
      border: 1px solid rgba(243, 200, 114, 0.35);
      color: #fde8bc;
      font-size: 0.92rem;
      line-height: 1.5;
      display: none;
    }

    /* Tela do Prêmio Final */
    .prize-box {
      text-align: center;
    }

    .pix-ticket {
      margin: 24px 0;
      padding: 26px 22px;
      border-radius: 20px;
      background: linear-gradient(145deg, rgba(185, 43, 58, 0.28), rgba(243, 200, 114, 0.14));
      border: 1px solid rgba(243, 200, 114, 0.5);
      box-shadow: 0 12px 34px rgba(0, 0, 0, 0.35);
    }

    .pix-label {
      font-size: 0.8rem;
      text-transform: uppercase;
      letter-spacing: 0.12em;
      color: var(--gold);
      font-weight: 700;
      margin-bottom: 8px;
    }

    .pix-value {
      font-family: "Cormorant Garamond", Georgia, serif;
      font-size: clamp(2.5rem, 7vw, 3.4rem);
      font-weight: 700;
      color: #ffffff;
      text-shadow: 0 2px 18px rgba(243, 200, 114, 0.35);
    }

    .pix-date {
      margin-top: 8px;
      font-size: 1rem;
      color: var(--gold-strong);
      font-weight: 600;
    }

    .love-letter {
      font-family: "Cormorant Garamond", Georgia, serif;
      font-style: italic;
      font-size: 1.38rem;
      line-height: 1.6;
      color: #fff8eb;
      margin: 20px 0 12px;
      padding: 0 6px;
    }

    .stats-note {
      font-size: 0.85rem;
      color: var(--muted);
      margin-top: 10px;
    }

    .hidden { display: none !important; }

    @media (max-width: 520px) {
      .card { padding: 26px 20px; }
      .question-text { font-size: 1.08rem; }
    }
  </style>
</head>
<body>
  <canvas id="snow-canvas"></canvas>

  <main class="wrapper">
    <!-- TELA INICIAL -->
    <section id="screen-intro" class="card">
      <div class="badge-top">🎄 Presente Especial de Natal</div>
      <h1>Feliz Natal, Camila!</h1>
      <p class="subtitle">
        Antes de abrir o seu presente deste ano, preparei um desafio exclusivo para você:
        <strong>15 enigmas de conhecimentos gerais</strong> (nível médio e difícil).
        <br /><br />
        A cada resposta certa, você destrava um novo selo até revelar o que está guardado no cofre final.
        Se errar alguma, não se preocupe — o enigma sempre te dará uma pista. ✨
      </p>
      <button id="btn-start" class="btn-primary">Desbloquear o Enigma</button>
    </section>

    <!-- TELA DAS PERGUNTAS -->
    <section id="screen-quiz" class="card hidden">
      <div class="progress-head">
        <span id="progress-label">Enigma 1 de 15</span>
        <span id="progress-pct">0%</span>
      </div>
      <div class="progress-track">
        <div id="progress-fill" class="progress-fill"></div>
      </div>

      <div class="meta-row">
        <span id="q-category" class="pill">Categoria</span>
        <span id="q-difficulty" class="pill">Nível</span>
      </div>

      <h2 id="q-text" class="question-text">Carregando enigma...</h2>

      <div id="options-list" class="options"></div>

      <div id="hint-box" class="hint-box"></div>
    </section>

    <!-- TELA DO PRÊMIO FINAL -->
    <section id="screen-prize" class="card prize-box hidden">
      <div class="badge-top">🔓 Todos os 15 Selos Abertos</div>
      <h1 id="prize-title">Cofre de Natal Desbloqueado!</h1>
      <p id="prize-subtitle" class="subtitle" style="margin-bottom: 10px;"></p>

      <div class="pix-ticket">
        <div class="pix-label">Pix Agendado Confirmado</div>
        <div id="prize-value" class="pix-value"></div>
        <div id="prize-date" class="pix-date"></div>
      </div>

      <p id="prize-message" class="love-letter"></p>
      <p id="prize-stats" class="stats-note"></p>

      <button id="btn-restart" class="btn-ghost">Refazer o Enigma</button>
    </section>
  </main>

  <script>
    const STORAGE_KEY = "enigma_camila_token_v1";
    const letters = ["A", "B", "C", "D"];
    let currentToken = localStorage.getItem(STORAGE_KEY) || "";
    let isBusy = false;

    const screenIntro = document.getElementById("screen-intro");
    const screenQuiz = document.getElementById("screen-quiz");
    const screenPrize = document.getElementById("screen-prize");

    function showScreen(el) {
      [screenIntro, screenQuiz, screenPrize].forEach((s) => s.classList.add("hidden"));
      el.classList.remove("hidden");
    }

    function renderQuestion(q) {
      showScreen(screenQuiz);
      const pct = Math.round(((q.number - 1) / q.total) * 100);
      document.getElementById("progress-label").textContent = `Enigma ${q.number} de ${q.total}`;
      document.getElementById("progress-pct").textContent = `${pct}%`;
      document.getElementById("progress-fill").style.width = `${pct}%`;

      document.getElementById("q-category").textContent = q.category;
      const diffEl = document.getElementById("q-difficulty");
      diffEl.textContent = `Nível ${q.difficulty}`;
      diffEl.className = q.difficulty.toLowerCase().includes("dif") ? "pill hard" : "pill";

      document.getElementById("q-text").textContent = q.question;

      const hintBox = document.getElementById("hint-box");
      hintBox.style.display = "none";
      hintBox.textContent = "";

      const list = document.getElementById("options-list");
      list.innerHTML = "";
      q.options.forEach((opt, idx) => {
        const btn = document.createElement("button");
        btn.className = "option-btn";
        btn.innerHTML = `<span class="letter">${letters[idx]}</span><span>${opt}</span>`;
        btn.addEventListener("click", () => submitAnswer(idx, btn));
        list.appendChild(btn);
      });
    }

    function renderPrize(data) {
      showScreen(screenPrize);
      const p = data.prize;
      document.getElementById("prize-title").textContent = p.titulo;
      document.getElementById("prize-subtitle").textContent = p.subtitulo;
      document.getElementById("prize-value").textContent = p.valor;
      document.getElementById("prize-date").textContent = `Agendado para o dia ${p.data_pix}`;
      document.getElementById("prize-message").textContent = `“${p.mensagem}”`;
      document.getElementById("prize-stats").textContent =
        `Desempenho: ${data.first_try} de ${data.total} enigmas acertados de primeira! 🎄`;
      launchGoldenSnow();
    }

    async function startNewGame() {
      const res = await fetch("/api/start", { method: "POST" });
      const data = await res.json();
      currentToken = data.token;
      localStorage.setItem(STORAGE_KEY, currentToken);
      renderQuestion(data.question);
    }

    async function submitAnswer(choice, btn) {
      if (isBusy) return;
      isBusy = true;

      try {
        const res = await fetch("/api/answer", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ token: currentToken, choice }),
        });
        const data = await res.json();

        if (!res.ok) {
          alert(data.error || "Erro inesperado. Reiniciando.");
          await startNewGame();
          return;
        }

        currentToken = data.token;
        localStorage.setItem(STORAGE_KEY, currentToken);

        if (data.correct) {
          btn.classList.add("correct");
          document.querySelectorAll(".option-btn").forEach((b) => (b.disabled = true));
          setTimeout(() => {
            if (data.finished) {
              renderPrize(data);
            } else {
              renderQuestion(data.next_question);
            }
            isBusy = false;
          }, 550);
        } else {
          btn.classList.add("wrong");
          btn.disabled = true;
          const hintBox = document.getElementById("hint-box");
          hintBox.innerHTML = `<strong>Quase lá! Dica do Enigma:</strong> ${data.hint}`;
          hintBox.style.display = "block";
          isBusy = false;
        }
      } catch (err) {
        alert("Erro de conexão. Tente novamente.");
        isBusy = false;
      }
    }

    document.getElementById("btn-start").addEventListener("click", startNewGame);
    document.getElementById("btn-restart").addEventListener("click", () => {
      localStorage.removeItem(STORAGE_KEY);
      startNewGame();
    });

    // Tenta retomar de onde Camila parou caso recarregue a página
    (async function init() {
      if (!currentToken) return;
      try {
        const res = await fetch("/api/resume", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ token: currentToken }),
        });
        const data = await res.json();
        if (!data.valid) {
          localStorage.removeItem(STORAGE_KEY);
          return;
        }
        if (data.finished) {
          renderPrize(data);
        } else {
          renderQuestion(data.question);
        }
      } catch (e) {}
    })();

    // Neve suave de fundo + efeito dourado ao concluir
    const canvas = document.getElementById("snow-canvas");
    const ctx = canvas.getContext("2d");
    let flakes = [];
    let celebrateMode = false;

    function resize() {
      canvas.width = window.innerWidth;
      canvas.height = window.innerHeight;
    }
    window.addEventListener("resize", resize);
    resize();

    for (let i = 0; i < 65; i++) {
      flakes.push({
        x: Math.random() * canvas.width,
        y: Math.random() * canvas.height,
        r: Math.random() * 2.6 + 1,
        d: Math.random() * 0.9 + 0.35,
        color: "rgba(255,255,255,0.55)",
      });
    }

    function launchGoldenSnow() {
      celebrateMode = true;
      for (let i = 0; i < 70; i++) {
        flakes.push({
          x: Math.random() * canvas.width,
          y: -10 - Math.random() * 180,
          r: Math.random() * 3.5 + 2,
          d: Math.random() * 1.8 + 0.9,
          color: i % 2 === 0 ? "rgba(243,200,114,0.85)" : "rgba(253,164,175,0.8)",
        });
      }
    }

    function drawSnow() {
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      for (const f of flakes) {
        ctx.beginPath();
        ctx.fillStyle = f.color;
        ctx.arc(f.x, f.y, f.r, 0, Math.PI * 2);
        ctx.fill();
        f.y += f.d;
        f.x += Math.sin(f.y * 0.012) * (celebrateMode ? 0.8 : 0.35);
        if (f.y > canvas.height + 10) {
          f.y = -10;
          f.x = Math.random() * canvas.width;
        }
      }
      requestAnimationFrame(drawSnow);
    }
    drawSnow();
  </script>
</body>
</html>
"""

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
