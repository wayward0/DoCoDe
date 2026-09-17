;; A reduced Logistics domain with a type hierarchy, used to exercise the
;; type-aware constraints: trucks drive within a city, airplanes fly between
;; airports, packages are loaded into and unloaded from vehicles.
(define (domain logistics-lite)
  (:requirements :strips :typing)
  (:types
    truck airplane - vehicle
    package vehicle - physobj
    airport - location
    city location physobj - object)
  (:predicates
    (in-city ?loc - location ?city - city)
    (at ?obj - physobj ?loc - location)
    (in ?pkg - package ?veh - vehicle))

  (:action load
    :parameters (?pkg - package ?veh - vehicle ?loc - location)
    :precondition (and (at ?pkg ?loc) (at ?veh ?loc))
    :effect (and (in ?pkg ?veh) (not (at ?pkg ?loc))))

  (:action unload
    :parameters (?pkg - package ?veh - vehicle ?loc - location)
    :precondition (and (in ?pkg ?veh) (at ?veh ?loc))
    :effect (and (at ?pkg ?loc) (not (in ?pkg ?veh))))

  (:action drive
    :parameters (?trk - truck ?from - location ?to - location ?city - city)
    :precondition (and (at ?trk ?from) (in-city ?from ?city) (in-city ?to ?city))
    :effect (and (at ?trk ?to) (not (at ?trk ?from))))

  (:action fly
    :parameters (?pln - airplane ?from - airport ?to - airport)
    :precondition (at ?pln ?from)
    :effect (and (at ?pln ?to) (not (at ?pln ?from)))))
