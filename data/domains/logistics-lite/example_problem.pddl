;; "Package p1 is at the depot in city c1. Deliver it to the airport of city c2."
(define (problem deliver-1)
  (:domain logistics-lite)
  (:objects
    c1 c2 - city
    depot - location
    apt1 apt2 - airport
    t1 - truck
    plane1 - airplane
    p1 - package)
  (:init
    (in-city depot c1) (in-city apt1 c1) (in-city apt2 c2)
    (at t1 depot) (at plane1 apt1) (at p1 depot))
  (:goal (at p1 apt2)))
