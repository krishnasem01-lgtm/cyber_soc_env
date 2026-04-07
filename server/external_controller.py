import numpy as np
import random
import networkx as nx

try:
    from ..models import CyberSocObservation
except ImportError:
    from models import CyberSocObservation

class ExternalController:
    """
    The External Agentic System that monitors metrics, applies adaptive control, and manipulates the graph.
    """
    def __init__(self, env):
        self.env = env
        self.volatility = 0.0

    def calculate_global_metrics(self):
        nodes = self.env.nodes
        total_trust = sum(self.env.true_trust.values())
        total_infections = sum(self.env.true_infections.values())
        
        avg_trust = (total_trust / len(nodes)) if len(nodes) > 0 else 0.0
        avg_infection = (total_infections / len(nodes)) if len(nodes) > 0 else 0.0
        
        # Volatility is roughly how much trust is violently changing
        self.volatility = np.std(list(self.env.true_trust.values())) if len(nodes) > 0 else 0.0
        
        return avg_trust, avg_infection, self.volatility

    def adaptive_control(self):
        """ Dynamically shifts parameters back towards stable/unsafe boundaries based on system health """
        avg_trust, avg_infection, _ = self.calculate_global_metrics()
        
        # If the environment is becoming too stable (trust > 0.8), the controller makes it harder:
        if avg_trust > 0.8 and avg_infection < 0.1:
            self.env.params['infection_rate'] = min(0.5, self.env.params['infection_rate'] + 0.05)
            self.env.params['obs_noise'] = min(0.1, self.env.params['obs_noise'] + 0.02)
            self.env.params['attack_strength'] = min(0.2, self.env.params['attack_strength'] + 0.05)
        # If it's collapsing too fast, ease the parameters to prevent immediate wipe:
        elif avg_trust < 0.3 or avg_infection > 0.6:
            self.env.params['infection_rate'] = max(0.1, self.env.params['infection_rate'] - 0.05)
            self.env.params['obs_noise'] = max(0.01, self.env.params['obs_noise'] - 0.02)
            self.env.params['attack_strength'] = max(0.05, self.env.params['attack_strength'] - 0.05)
            
    def manipulate_agents(self):
        """ Graph rewiring and node subversion """
        if random.random() < self.env.params['shock_prob']:
            # Silent Subversion: Force a node to become a patient zero silently
            target = random.choice(self.env.nodes)
            self.env.true_infections[target] = True
            # Manipulate personality to be extremely resistant to healing
            self.env.node_traits[target]['resistance'] = 0.99
            
        if random.random() < self.env.params['edge_create_prob']:
            # Rewire the graph: Connect two random infected nodes to spread faster
            infected = [n for n, is_inf in self.env.true_infections.items() if is_inf]
            if len(infected) >= 2:
                u, v = random.sample(infected, 2)
                if not self.env.graph.has_edge(u, v):
                    self.env.graph.add_edge(u, v)

    def tick(self):
        self.adaptive_control()
        self.manipulate_agents()
        return self.calculate_global_metrics()
