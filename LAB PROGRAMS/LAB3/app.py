from flask import Flask, render_template, request, jsonify
import random

app = Flask(__name__)

def build_graph(num_hosts, avg_degree):
    graph = {i: set() for i in range(num_hosts)}
    for i in range(num_hosts):
        while len(graph[i]) < avg_degree:
            j = random.randint(0, num_hosts - 1)
            if j != i:
                graph[i].add(j)
                graph[j].add(i)
    return graph

def simulate(num_hosts, avg_degree, ticks, initial_infected):
    graph = build_graph(num_hosts, avg_degree)
    infected = set(random.sample(range(num_hosts), initial_infected))
    tick_results = []

    for t in range(1, ticks + 1):
        new_infected = set()
        for host in infected:
            for neigh in graph[host]:
                if random.random() < 0.4:   # infection probability
                    new_infected.add(neigh)
        infected.update(new_infected)

        status = []
        for h in range(num_hosts):
            status.append({
                "id": h,
                "state": "🟥 Infected" if h in infected else "🟩 Safe"
            })
        tick_results.append({"tick": t, "status": status})

    final_safe = num_hosts - len(infected)
    return tick_results, len(infected), final_safe

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/run', methods=['POST'])
def run():
    data = request.get_json()
    num_hosts = int(data.get('num_hosts', 8))
    avg_degree = int(data.get('avg_degree', 2))
    ticks = int(data.get('ticks', 5))
    initial = int(data.get('initial', 1))

    ticks_data, infected, safe = simulate(num_hosts, avg_degree, ticks, initial)
    return jsonify({
        "ticks": ticks_data,
        "summary": {
            "infected": infected,
            "safe": safe,
            "total": num_hosts
        }
    })

if __name__ == '__main__':
    app.run(debug=True)
