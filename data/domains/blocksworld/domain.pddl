;; Classic 4-operator BlocksWorld (untyped, STRIPS).
(define (domain blocksworld)
  (:requirements :strips)
  (:predicates
    (on ?x ?y)        ; block x is directly on block y
    (ontable ?x)      ; block x is on the table
    (clear ?x)        ; nothing is on top of block x
    (handempty)       ; the gripper holds nothing
    (holding ?x))     ; the gripper holds block x

  (:action pick-up
    :parameters (?x)
    :precondition (and (clear ?x) (ontable ?x) (handempty))
    :effect (and (holding ?x)
                 (not (ontable ?x)) (not (clear ?x)) (not (handempty))))

  (:action put-down
    :parameters (?x)
    :precondition (holding ?x)
    :effect (and (ontable ?x) (clear ?x) (handempty)
                 (not (holding ?x))))

  (:action stack
    :parameters (?x ?y)
    :precondition (and (holding ?x) (clear ?y))
    :effect (and (on ?x ?y) (clear ?x) (handempty)
                 (not (holding ?x)) (not (clear ?y))))

  (:action unstack
    :parameters (?x ?y)
    :precondition (and (on ?x ?y) (clear ?x) (handempty))
    :effect (and (holding ?x) (clear ?y)
                 (not (on ?x ?y)) (not (clear ?x)) (not (handempty)))))
