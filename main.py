from flask import Flask, render_template, request, redirect, url_for
from tinydb import TinyDB, Query
import os

app = Flask(__name__)
db = TinyDB('quiz_results.json')

# Lista de perguntas
questions = [
    "Gosto de entender como softwares e aplicativos funcionam internamente.",
    "Tenho interesse em robótica e em como máquinas podem ser automatizadas.",
    "Prefiro resolver problemas por meio de lógica e programação.",
    "Gosto de montar e testar circuitos eletrônicos.",
    "Tenho curiosidade em aprender linguagens de programação.",
    "Acho interessante projetar sistemas que unam mecânica, eletrônica e computação.",
    "Tenho facilidade em raciocínio lógico e pensamento abstrato.",
    "Gosto de trabalhar com ferramentas, sensores e motores.",
    "Sinto satisfação ao criar sites, programas ou jogos.",
    "Prefiro atividades práticas com componentes físicos e equipamentos industriais."
]

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/start', methods=['POST'])
def start_quiz():
    name = request.form['name']
    age = request.form['age']
    
    # Salva os dados iniciais na sessão (simplificado)
    user_data = {
        'name': name,
        'age': age,
        'answers': [],
        'current_question': 0
    }
    
    # Usaremos cookies via parâmetros na URL para simplicidade
    return redirect(url_for('question', question_num=0, name=name, age=age))

@app.route('/question/<int:question_num>')
def question(question_num):
    if question_num >= len(questions):
        return redirect(url_for('results', 
                               name=request.args.get('name'),
                               age=request.args.get('age'),
                               answers=','.join(request.args.get('answers', '').split(','))))
    
    name = request.args.get('name', '')
    age = request.args.get('age', '')
    answers = request.args.get('answers', '').split(',')
    
    return render_template('question.html', 
                         question=questions[question_num],
                         question_num=question_num,
                         total_questions=len(questions),
                         name=name,
                         age=age,
                         answers=','.join(answers))

@app.route('/answer', methods=['POST'])
def answer():
    question_num = int(request.form['question_num'])
    answer = request.form['answer']
    name = request.form['name']
    age = request.form['age']
    
    answers = request.form.get('previous_answers', '').split(',')
    if answers == ['']:
        answers = []
    
    answers.append(answer)
    
    next_question = question_num + 1
    
    if next_question >= len(questions):
        # Todas as perguntas respondidas, vai para resultados
        return redirect(url_for('results', 
                               name=name, 
                               age=age, 
                               answers=','.join(answers)))
    else:
        # Vai para próxima pergunta
        return redirect(url_for('question', 
                               question_num=next_question,
                               name=name,
                               age=age,
                               answers=','.join(answers)))

@app.route('/results')
def results():
    name = request.args.get('name', '')
    age = request.args.get('age', '')
    answers_str = request.args.get('answers', '')
    
    if not answers_str:
        return redirect(url_for('index'))
    
    answers = answers_str.split(',')
    
    # Calcula pontuação
    ads_score = 0
    mecatronica_score = 0
    
    for i, answer in enumerate(answers):
        if answer:  # Verifica se não está vazio
            points = int(answer)
            # Perguntas ímpares (0-based) são ADS, pares são Mecatrônica
            if i % 2 == 0:  # Ímpar na visão do usuário (0, 2, 4...)
                ads_score += points
            else:  # Par na visão do usuário (1, 3, 5...)
                mecatronica_score += points
    
    # Determina resultado
    if ads_score > mecatronica_score:
        result = "Análise e Desenvolvimento de Sistemas"
    elif mecatronica_score > ads_score:
        result = "Mecatrônica"
    else:
        result = "Empate - Você tem aptidão para ambas as áreas!"
    
    # Salva no banco de dados
    db.insert({
        'name': name,
        'age': age,
        'ads_score': ads_score,
        'mecatronica_score': mecatronica_score,
        'result': result,
        'answers': answers
    })
    
    return render_template('results.html',
                         name=name,
                         ads_score=ads_score,
                         mecatronica_score=mecatronica_score,
                         result=result,
                         total_questions=len(questions))

if __name__ == '__main__':
    # Cria a pasta static se não existir
    if not os.path.exists('static'):
        os.makedirs('static')
    if not os.path.exists('static/img'):
        os.makedirs('static/img')
    
    app.run(debug=True, host='0.0.0.0', port=5000)