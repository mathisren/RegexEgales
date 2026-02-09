import copy as cp


class automate:
    """
    classe de manipulation des automates
    l'alphabet est l'ensemble des caractères alphabétiques minuscules et "E" pour epsilon, 
    et "O" pour l'automate vide
    """
    
    def __init__(self, expr="O"):
        """
        construit un automate élémentaire pour une expression régulière expr 
            réduite à un caractère de l'alphabet, ou automate vide si "O"
        identifiant des états = entier de 0 à n-1 pour automate à n états
        état initial = état 0
        """
        
        # alphabet
        self.alphabet = list("abc")
        # l'expression doit contenir un et un seul caractère de l'alphabet
        if expr not in (self.alphabet + ["O", "E"]):
            raise ValueError("l'expression doit contenir un et un seul\
                           caractère de l'alphabet " + str(self.alphabet))
        # nombre d'états
        if expr == "O":
            # langage vide
            self.n = 1
        elif expr == "E":
            self.n = 1
        else:
            self.n = 2
        # états finals: liste d'états (entiers de 0 à n-1)
        if expr == "O":
            self.final = []
        elif expr == "E":
            self.final = [0]
        else:
            self.final = [1]
        # transitions: dico indicé par (état, caractère) qui donne la liste des états d'arrivée
        self.transition =  {} if (expr in ["O", "E"]) else {(0,expr): [1]}
        # nom de l'automate: obtenu par application des règles de construction
        self.name = "" if expr == "O" else "(" + expr + ")" 
        
    def __str__(self):
        """affichage de l'automate par fonction print"""
        res = "Automate " + self.name + "\n"
        res += "Nombre d'états " + str(self.n) + "\n"
        res += "Etats finals " + str(self.final) + "\n"
        res += "Transitions:\n"
        for k,v in self.transition.items():    
            res += str(k) + ": " + str(v) + "\n"
        res += "*********************************"
        return res
    
    def ajoute_transition(self, q0, a, qlist):
        """ ajoute la liste de transitions (q0, a, q1) pour tout q1 
            dans qlist à l'automate
            qlist est une liste d'états
        """
        if not isinstance(qlist, list):
            raise TypeError("Erreur de type: ajoute_transition requiert une liste à ajouter")
        if (q0, a) in self.transition:
            self.transition[(q0, a)] = self.transition[(q0, a)] + qlist
        else:
            self.transition.update({(q0, a): qlist})
    
    
def concatenation(a1, a2): 
    """Retourne l'automate qui reconnaît la concaténation des 
    langages reconnus par les automates a1 et a2"""

    # Création du nouvel automate 
    a = automate("O")

    nouveau_dico = {}

    # Décalage des états du second automate 
    # cle = (état, transition) / valeur = list d'états finaux
    for cle, valeur in a2.transition.items():
        cle = (cle[0] + a1.n, cle[1])
        valeur = [v + a1.n for v in valeur]
        nouveau_dico[cle] = valeur

    # On ajoute les transitions avec les transitions correctes
    a.transition = { **a1.transition, **nouveau_dico}


    # Ajout des e-transitions de TOUT les etats finaux de a1 vers le premier de a2
    for q in a1.final:
        if (q, "E") in a.transition:
            a.transition[(q, "E")].append(a1.n)
        else:
            a.transition[(q, "E")] = [a1.n]

    # Décalage des états finaux de a2 + ajout
    a.final = [q + a1.n for q in a2.final]

    # Nombre d'état -  on additione le nombre d'états du premier et du second automate    
    a.n = a1.n + a2.n   
    a.name = f"(CONCATENATION({a1.name}, {a2.name}))"
    return a

def union(a1, a2):
    """Retourne l'automate qui reconnaît l'union des 
    langages reconnus par les automates a1 et a2""" 
    a = automate("O")

    a.n = 1 + a1.n +a2.n 

    nouveau_dico_1 = {}
    for cle, valeur in a1.transition.items():
        cle = (cle[0] + 1, cle[1])
        valeur = [v + 1 for v in valeur]
        nouveau_dico_1[cle] = valeur

    nouveau_dico_2 = {}
    for cle, valeur in a2.transition.items():
        cle = (cle[0] + 1 + a1.n, cle[1])
        valeur = [v + 1+  a1.n for v in valeur]
        nouveau_dico_2[cle] = valeur

    a.transition = { (0, "E"): [1, 1 + a1.n], **nouveau_dico_1, **nouveau_dico_2 }

    a.final = [q + 1 for q in a1.final] + [q + 1 + a1.n for q in a2.final] 

    a.name = f"(UNION({a1.name}, {a2.name}))"

    return a

def etoile(a1):
    """Retourne l'automate qui reconnaît l'étoile de Kleene du 
    langage reconnu par l'automate a""" 
    a = automate("O")

    a.n = 1 + a1.n

    a.final = (
        [0]+ [q + 1 for q in a1.final]
         )

    nouveau_dico = {}
    for cle, valeur in a1.transition.items():
        cle = (cle[0] + 1, cle[1])
        valeur = [v + 1 for v in valeur]
        nouveau_dico[cle] = valeur

    a.transition = { (0, "E"): [1] , **nouveau_dico}

    for q in [q + 1 for q in a1.final]:
        a.ajoute_transition(q, 'E', [1,])
        # if (q, "E") in a.transition:
        #     a.transition[(q, "E")].append(1)
        # else:
        #     a.transition[(q, "E")] = [1]

    a.alphabet = a1.alphabet
    a.name = f"(ETOILE({a1.name}))"

    return a

def acces_epsilon(a):
    """ retourne la liste pour chaque état des états accessibles par epsilon
        transitions pour l'automate a
        res[i] est la liste des états accessible pour l'état i
    """
    # on initialise la liste résultat qui contient au moins l'état i pour chaque état i
    res = [[i] for i in range(a.n)]
    for i in range(a.n):
        candidats = list(range(i)) + list(range(i+1, a.n))
        new = [i]
        while True:
            # liste des epsilon voisins des états ajoutés en dernier:
            voisins_epsilon = []
            for e in new:
                if (e, "E") in a.transition.keys():
                    voisins_epsilon += [j for j in a.transition[(e, "E")]]
            # on calcule la liste des nouveaux états:
            new = list(set(voisins_epsilon) & set(candidats))
            # si la nouvelle liste est vide on arrête:
            if new == []:
                break
            # sinon on retire les nouveaux états ajoutés aux états candidats
            candidats = list(set(candidats) - set(new))
            res[i] += new 
    return res


def supression_epsilon_transitions(a):
    """ retourne l'automate équivalent sans epsilon transitions
    """
    # on copie pour éviter les effets de bord     
    a = cp.deepcopy(a)
    res = automate()
    res.name = a.name
    res.n = a.n
    res.final = a.final
    # pour chaque état on calcule les états auxquels il accède
    # par epsilon transitions.
    acces = acces_epsilon(a)
    # on retire toutes les epsilon transitions
    res.transition = {c: j for c, j in a.transition.items() if c[1] != "E"}
    for i in range(a.n):
        # on ajoute i dans les états finals si accès à un état final:
        if (set(acces[i]) & set(a.final)):
            if i not in res.final:
                res.final.append(i)
        # on ajoute les nouvelles transitions en parcourant toutes les transitions
        for c, v in a.transition.items():
            if c[1] != "E" and c[0] in acces[i]:
                res.ajoute_transition(i, c[1], v)
    return res

def determinisation(a):
    """ retourne l'automate équivalent déterministe
        la construction garantit que tous les états sont accessibles
        automate d'entrée sans epsilon-transitions
    """     
    a1 = automate("O")
    correspondance_etats = [{0}]

    compteur = 0

    while compteur != len(correspondance_etats):
        if any(q in a.final for q in correspondance_etats[compteur]):
            a1.final += [compteur]
        for l in a.alphabet:
            etats_atteignables = []

            for q in correspondance_etats[compteur]:
                etats_atteignables += a.transition.get((q, l), [])

            etats_atteignables = set(etats_atteignables) # on s'assure que tous les états sont uniques

            if etats_atteignables:
                if not etats_atteignables in correspondance_etats:
                    correspondance_etats.append(etats_atteignables)
                a1.transition[(compteur, l)] = [correspondance_etats.index(etats_atteignables)]
        compteur += 1

    a1.n = compteur

    a1.name = f"(DETER({a.name}))"

    return a1

def completion(a):
    """ retourne l'automate a complété
        l'automate en entrée doit être déterministe
        On ajoute un dernier état poubelle
        Toutes les transitions non existantes sont créées vers cet état poubelle, y compris de l'état poubelle à lui même
    """
    a = cp.deepcopy(a) # Pour éviter les effets de bord (inspiré par minimisation())
    a.n += 1

    for q in range(a.n):
        for l in a.alphabet:
            if not a.transition.get((q,l), False):
                a.transition[(q, l)] = [a.n-1]

    a.name = f"(COMPLETION({a.name}))"

    return a

def minimisation(a):
    """ retourne l'automate minimum
        a doit être déterministe complet
        algo par raffinement de partition (algo de Moore)
    """
    # on copie pour éviter les effets de bord     
    a = cp.deepcopy(a)
    res = automate()
    res.name = a.name
    
    # Étape 1 : partition initiale = finaux / non finaux
    part = [set(a.final), set(range(a.n)) - set(a.final)]
    # on retire les ensembles vides
    part = [e for e in part if e != set()]  
    
    # Étape 2 : raffinement jusqu’à stabilité
    modif = True
    while modif:
        modif = False
        new_part = []
        for e in part:
            # sous-ensembles à essayer de séparer
            classes = {}
            for q in e:
                # signature = tuple des indices des blocs atteints pour chaque lettre
                signature = []
                for c in a.alphabet:
                    for i, e2 in enumerate(part):
                        if a.transition[(q, c)][0] in e2:
                            signature.append(i)
                # on ajoute l'état q à la clef signature calculée
                classes.setdefault(tuple(signature), set()).add(q)
            if len(classes) > 1:
                # s'il y a >2 signatures différentes on a séparé des états dans e
                modif = True
                new_part.extend(classes.values())
            else:
                new_part.append(e)
        part = new_part
    # on réordonne la partition pour que le premier sous-ensemble soit celui qui contient l'état initial
    for i, e in enumerate(part):
        if 0 in e:
            part[0], part[i] = part[i], part[0]
            break
 
     
    # Étape 3 : on construit le nouvel automate minimal
    mapping = {}
    # on associe à chaque état q le nouvel état i
    # obtenu comme étant l'indice du sous-ensemble de part
    for i, e in enumerate(part):
        for q in e:
            mapping[q] = i

    res.n = len(part)
    res.final = list({mapping[q] for q in a.final if q in mapping})
    for i, e in enumerate(part):
        # on récupère un élément de e:
        representant = next(iter(e))
        for c in a.alphabet:
            q = a.transition[(representant, c)][0]
            res.transition[(i, c)] = [mapping[q]]
    return res
    

def tout_faire(a):
    a1 = supression_epsilon_transitions(a)
    a2 = determinisation(a1)
    a3 = completion(a2)
    a4 = minimisation(a3)
    return a4


def egal(a1, a2):
    if a1.n != a2.n:
        return False
    
    if set(a1.final) != set(a2.final):
        return False

    for k,v in a1.transition.items():
        if not (k in a2.transition.keys() and set(a2.transition[k]) == set(v)):
            return False
    for k,v in a2.transition.items():
        if not (k in a1.transition.keys() and set(a1.transition[k]) == set(v)):
            return False

    return True