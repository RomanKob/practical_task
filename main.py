import json
from tokenize import String

import matplotlib.pyplot as plt
def get_data():
    sessions = []
    with open("sessions.jsonl") as f:
        for line in f:
            line = line.strip()
            if line:
                sessions.append(json.loads(line))
    return sessions
def get_unique_id(sessions):
    Ids_freq = dict()
    for session in sessions:
        for key in session:
            if key in Ids_freq:
                Ids_freq[key] += 1
            else:
                Ids_freq[key] = 1
    return Ids_freq
def print_full_unique_sessions(sessions):
    result = []
    for session in sessions:
        if(len(session) == len(set(session))):
            result.append(1)
        else:
            result.append(len(session) - len(set(session)))
    print(len([i for i in result if i == 1]))

def train_test_split(
    sessions: list[list[int]],
) -> tuple[list[list[int]], list[int]]:
    train_sessions = [session[:-1] for session in sessions]
    test_targets = [session[-1] for session in sessions]
    return train_sessions, test_targets

def GetTransitions(sessions):
    transitions = dict()
    total_transitions = dict()
    for session in sessions:
        for i in range(len(session) - 1):
            temp = f"{session[i]}-{session[i + 1]}"
            if temp not in transitions:
                transitions[temp] = 1
            else:
                transitions[temp] += 1
            if session[i] not in total_transitions:
                total_transitions[session[i]] = 1
                continue
            total_transitions[session[i]] += 1
    return transitions, total_transitions
def hit_at_k(
    recommendations: list[list[int]],
    true_items: list[int],
    k: int = 10,
) -> float:
    assert len(recommendations) == len(true_items), \
        "recommendations и true_items должны совпадать по длине"

    hits = 0
    for recs, true_item in zip(recommendations, true_items):
        if true_item in recs[:k]:
            hits += 1

    return hits / len(true_items)

if __name__ == '__main__':
    sessions = get_data()
    unique_ids = get_unique_id(sessions)
    sorted_sessions = dict(sorted(unique_ids.items()))
    plt.scatter(sorted_sessions.keys(), sorted_sessions.values(), alpha=0.5)
    plt.show()
    train_sessions, test_targets = train_test_split(sessions)
    transitions, total_transitions = GetTransitions(train_sessions)
    probability = dict()
    for key in transitions.keys():
        temp = str(key).split("-")
        count = total_transitions[int(temp[0])]
        amount_transitions = transitions[key]
        name = temp[1] + "-" + temp[0]
        probability[name] = amount_transitions / count
    for i in range(len(total_transitions)):
        for j in range(len(total_transitions)):
            if i == j:
                continue
            temp = f"{i}-{j}"
            if temp not in probability:
                if total_transitions[i] == 0:
                    probability[temp] = 1 / sum(probability.values())
                    continue
                probability[temp] = total_transitions[i] / sum(total_transitions.values())
    sorted_probability = dict(sorted(probability.items(), key=lambda x: x[1], reverse=True))
    recomendations = []
    for session in train_sessions:
        temp_list = []
        for key in (sorted_probability.keys()):
            temp = str(key).split("-")
            if session[-1] == int(temp[0]):
                temp_list.append(int(temp[1]))
            if len(temp_list) == 10:
                break
        recomendations.append(temp_list)
    print(hit_at_k(recomendations, test_targets))