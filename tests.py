from automate import *

def test_concatenation():
    """
    TEST N1
    On teste la concaténation simple de l'automate reconnaissant a, et l'automate reconnaissant b
    """
    a1 = automate("a")
    a2 = automate("b")
    a = concatenation(a1, a2)
    assert a.n == 4
    assert a.final == [3]
    assert (0, "a") in a.transition
    assert (2, "b") in a.transition
    assert (1, "E") in a.transition
    assert a.transition[(1, "E")] == [2]

    """
    TEST N2
    On teste la concaténation de l'automate reconnaissant a, et l'automate reconnaissant b ou c
    """
    a1 = automate("a")
    a2 = automate("O")

    a2.final = [1]
    a2.transition = {(0, 'b'):[1], (0, 'c'):[1]}
    a2.n = 2

    a = concatenation(a1, a2)
    assert a.n == 4
    assert a.final == [3]
    assert (0, "a") in a.transition
    assert (2, "b") in a.transition
    assert (2, "c") in a.transition
    assert (1, "E") in a.transition
    assert a.transition[(1, "E")] == [2]

    """
    TEST N3
    On teste la concaténation de l'automate reconnaissant a union (b union c)
    """

    a1 = automate

def test_union():
    """
    TEST N1
    On teste l'union simple de l'automate reconnaissant a, et l'automate reconnaissant b
    """
    a1 = automate("a")
    a2 = automate("b")
    a = union(a1, a2)
    assert a.n == 5
    assert a.final == [2, 4]
    assert (0, "E") in a.transition
    assert a.transition[(0, "E")] == [1, 3]
    assert (1, "a") in a.transition
    assert (3, "b") in a.transition

    """
    TEST N2
    On teste l'union de l'automate reconnaissant a*, et l'automate reconnaissant la concaténation bc
    """
    a1 = automate("a")
    a1 = etoile(a1)
    a2 = automate("O")
    a2.final = [2]
    a2.transition = {(0, 'b'):[1], (1, 'c'):[2]}
    a2.n = 3

    a = union(a1, a2)
    assert a.n == 7  # 5 (union de base) + 2 (pour a*) + 3 (pour bc) - 2 (états initiaux fusionnés)
    assert a.final == [1, 3, 6] 
    assert (0, "E") in a.transition
    assert (2, "a") in a.transition
    assert (4, "b") in a.transition
    assert (5, "c") in a.transition

def test_etoile():
    """
    TEST N1
    On teste l'étoile de Kleene de l'automate reconnaissant a
    """
    a1 = automate("a")
    a = etoile(a1)
    assert a.n == 3
    assert a.final == [0, 2]
    assert (0, "E") in a.transition
    assert (2, "E") in a.transition
    assert a.transition[(2, "E")] == [1]

    """
    TEST N2
    On teste l'étoile de Kleene de l'automate reconnaissant ab
    """
    a1 = automate("a")
    a1.n = 3
    a1.final = [2]
    a1.transition = {(0, "a"): [1], (1, "b"): [2]}
    a = etoile(a1)
    assert a.n == 4
    assert a.final == [0, 3]
    assert (0, "E") in a.transition
    assert a.transition[(0, "E")] == [1]
    assert (3, "E") in a.transition
    assert a.transition[(3, "E")] == [1]

def test_determinisation():
    a = automate("a")
    a.ajoute_transition(0, "E", [1])
    a.final = [1]
    a = supression_epsilon_transitions(a)
    a = determinisation(a)
    assert a.n == 2
    assert a.final == [0, 1] # 0 et 1 parce qu'on a supprimé les epsilon transitions
    assert (0, "a") in a.transition

    """
    TEST N2
    On teste la déterminisation d'un automate déterministe
    """
    a = automate("a")
    a = determinisation(a)
    assert a.n == 2
    assert a.final == [1]
    assert (0, "a") in a.transition
    assert a.transition[(0, "a")] == [1]

    """
    TEST N3
    On teste la déterminisation d'un automate avec plusieurs états finaux
    """
    a = automate("a")
    a.n = 3
    a.final = [1, 2]
    a.transition = {(0, "a"): [1, 2], (1, "b"): [2]}
    a = supression_epsilon_transitions(a)
    a = determinisation(a)
    assert a.n == 3
    assert a.final == [1, 2]
    assert (0, "a") in a.transition
    assert (1, "b") in a.transition

def test_completion():
    a = automate("a")
    a = completion(a)
    assert a.n == 3
    assert (0, "a") in a.transition
    assert (0, "b") in a.transition
    assert (0, "c") in a.transition
    assert a.transition[(0, "b")] == [2]

    """
    TEST N2
    On teste la complétion d'un automate avec plusieurs lettres
    """
    a = automate("a")
    a.n = 3
    a.final = [2]
    a.transition = {(0, "a"): [1], (1, "c"):[2]}
    a = completion(a)
    assert a.n == 4
    for i in range(0, a.n):
        for l in a.alphabet:
            assert (i, l) in a.transition

def test_egal():
    a1 = automate("a")
    a2 = automate("a")
    a1 = tout_faire(a1)
    a2 = tout_faire(a2)
    assert egal(a1, a2)
    assert egal(a2, a1)

    a1 = automate("a")
    a2 = automate("a")
    a1.ajoute_transition(0, "b", [1])
    a1 = tout_faire(a1)
    a2 = tout_faire(a2)
    assert not egal(a1, a2)
    assert not egal(a2, a1)


    a1 = automate("a")
    a2 = etoile(a1)

    a3 = automate("c")
    a4 = etoile(a1)

    a5 = tout_faire(union(a2, a4))
    a6 = tout_faire(union(a4, a2))

    assert egal(a5, a6)
    assert egal(a6, a5)


def run_tests():
    test_concatenation()
    test_union()
    test_etoile()
    test_determinisation()
    test_completion()
    test_egal()
    print("Tous les tests sont validés.")

if __name__ == "__main__":
    run_tests()
