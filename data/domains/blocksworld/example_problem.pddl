;; "Blocks a, b and c are on the table. Build the tower a on b on c."
(define (problem tower-3)
  (:domain blocksworld)
  (:objects a b c)
  (:init
    (ontable a) (ontable b) (ontable c)
    (clear a) (clear b) (clear c)
    (handempty))
  (:goal (and (on a b) (on b c))))
