"""Safe Virus Simulation Tool - Tick-by-Tick Host Status"""
import random
from collections import deque
import streamlit as st
import pandas as pd
import time

# Single malware profile
MALWARE_PROFILE = {
    "name": "NoisyWorm",
    "signature": "NWORM_SIG_v1",
    "infection_strength": 0.6,
    "stealth": 0.2,
    "behavior_intensity": 6,
}

# Host class
class Host:
    def __init__(self, host_id):
        self.id = host_id
        self.neighbors = set()
        self.infected, self.malware = False, None
        self.quarantined, self.patched = False, False
        self.activity_history = deque(maxlen=10)

    def add_neighbor(self, other):
        self.neighbors.add(other)

    def generate_activity(self):
        base = random.randint(1, 3)
        mal = 0
        if self.infected:
            mal = int(MALWARE_PROFILE["behavior_intensity"] * random.uniform(0.8, 1.2))
        activity = base + mal
        self.activity_history.append(activity)
        return activity

# Detection engines
HEURISTIC_THRESHOLD = 7
ANOMALY_FACTOR = 3
PATCH_EFFECTIVENESS = 0.6

def signature_detection(host):
    if host.infected:
        return True, f"Signature matched: {MALWARE_PROFILE['signature']}"
    return False, None

def heuristic_detection(host):
    if not host.activity_history:
        return False, None
    avg = sum(host.activity_history) / len(host.activity_history)
    stealth = 1.0 / MALWARE_PROFILE["stealth"] if host.infected else 1
    score = avg * stealth
    return (score >= HEURISTIC_THRESHOLD, f"Heuristic: score={score:.1f}") if score >= HEURISTIC_THRESHOLD else (False, None)

def anomaly_detection(host):
    if len(host.activity_history) < 3:
        return False, None
    baseline = sum(list(host.activity_history)[:-1]) / (len(host.activity_history) - 1)
    last = host.activity_history[-1]
    return (last >= baseline * ANOMALY_FACTOR, f"Anomaly: last={last}, base={baseline:.1f}") if baseline > 0 else (False, None)

DETECTION_ENGINES = [signature_detection, heuristic_detection, anomaly_detection]

def create_network(n, avg_deg):
    hosts = [Host(i) for i in range(n)]
    for i in range(n):
        while len(hosts[i].neighbors) < avg_deg:
            j = random.randrange(n)
            if j != i:
                hosts[i].add_neighbor(j)
                hosts[j].add_neighbor(i)
    return hosts

# Streamlit simulation with tick-by-tick updates
def run_sim_tick_by_tick(num_hosts, avg_degree, sim_ticks, initial_infected):
    hosts = create_network(num_hosts, avg_degree)
    for idx in random.sample(range(num_hosts), initial_infected):
        hosts[idx].infected, hosts[idx].malware = True, MALWARE_PROFILE["name"]

    stats = {"infected": initial_infected, "detections": 0, "quarantined": 0, "patched": 0}

    st.subheader("Simulation Progress")

    # Create empty dataframe container for live update
    status_df = pd.DataFrame({"Host ID": [h.id for h in hosts],
                              "Status": ["Healthy"]*num_hosts})
    df_placeholder = st.empty()
    tick_placeholder = st.empty()

    for tick in range(1, sim_ticks+1):
        tick_placeholder.write(f"### Tick {tick}")

        # Activity + Detection
        for host in hosts:
            if host.quarantined:
                host.activity_history.append(0)
                continue
            host.generate_activity()
            for engine in DETECTION_ENGINES:
                detected, _ = engine(host)
                if detected:
                    stats["detections"] += 1
                    host.quarantined = True
                    stats["quarantined"] += 1
                    # Emergency patch neighbors
                    for nb in host.neighbors:
                        n = hosts[nb]
                        if not n.patched and random.random() < 0.3:
                            n.patched = True
                            stats["patched"] += 1
                    break

        # Propagation
        for host in [h for h in hosts if h.infected and not h.quarantined]:
            for nb in host.neighbors:
                n = hosts[nb]
                if not n.infected and not n.quarantined:
                    infect_prob = MALWARE_PROFILE["infection_strength"] * (1 - PATCH_EFFECTIVENESS if n.patched else 1)
                    if random.random() < infect_prob:
                        n.infected, n.malware = True, MALWARE_PROFILE["name"]
                        stats["infected"] += 1

        # Update host status dataframe
        status_df["Status"] = [
            "Quarantined" if h.quarantined else
            "Infected" if h.infected else
            "Patched" if h.patched else
            "Healthy" for h in hosts
        ]
        df_placeholder.dataframe(status_df)

        # Small pause to visualize ticks
        time.sleep(0.5)

    return hosts, stats

# Streamlit UI
def main():
    st.title("Tick-by-Tick Safe Virus Simulation Tool")
    st.markdown("Watch how malware spreads, gets detected, and hosts are patched in real time!")

    # Typed inputs
    num_hosts = int(st.text_input("Number of hosts", value="20"))
    avg_degree = int(st.text_input("Average connections per host", value="3"))
    sim_ticks = int(st.text_input("Simulation ticks", value="15"))
    initial_infected = int(st.text_input("Initially infected hosts", value="2"))

    if st.button("Run Simulation"):
        hosts, stats = run_sim_tick_by_tick(num_hosts, avg_degree, sim_ticks, initial_infected)

        # Summary statement
        summary = (f"Simulation complete: {stats['infected']} total infected, "
                   f"{stats['detections']} detections, {stats['quarantined']} quarantined, "
                   f"{stats['patched']} patched.")
        st.subheader("Simulation Summary")
        st.write(summary)

if __name__ == "__main__":
    main()
