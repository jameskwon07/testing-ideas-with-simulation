# What else I tried to make the results spread apart

Six attempts, one at a time. The post only names them. The results are here.

These are the original exploration scripts. **The comments and the output are in Korean.** Notes that referred to private working files were removed. Each script writes its output to `results/`.

| What I tried | What happened | Script | Output |
|---|---|---|---|
| Shocks that hit everyone at once | The society kept moving, even when it was large. When each society had its own history of shocks, the gap between societies kept growing only if the shocks never faded, until it hit the floor or the ceiling. | `shared_shocks.py` | [txt](results/shared_shocks.txt) |
| Advantage passed down in families | The gap between families kept growing only when all of it was inherited and people married only their equals. | `inherited_advantage.py` | [txt](results/inherited_advantage.txt) |
| Overreaction to the previous generation | When the reaction was strong enough, the society swung back and forth without settling. Below that point it settled at 13%. | `overreaction.py` | [txt](results/overreaction.txt) |
| New customs that keep arriving | The most popular custom kept changing, but the overall pattern stayed the same. | `new_customs.py` | [txt](results/new_customs.txt) |
| Walls between people who share too little (Axelrod's model) | The walls could freeze the society into many pieces: 3 to 59 regions on a 10 × 10 grid, depending on the random seed, with 15 possible values per trait. With 5 values it ended as one. | `axelrod_culture.py` | [txt](results/axelrod_culture.txt) |
| Walls between people who share too little (my family model) | With the settings I chose first, the walls pulled the society together. With fewer meetings between children, or more new values, they changed nothing. | `walls.py`, `walls_model.py` | [txt](results/walls.txt) |
| People who change the rules after seeing the results | Some versions settled. In others the rules piled up, froze, kept swinging, or split strict families from loose ones. | `changing_rules.py` and three helper files | [txt](results/changing_rules.txt) |

`new_customs.py` and `axelrod_culture.py` are separate models. The others start from the family model.

The culture model is not my design. It is from Robert Axelrod, "The Dissemination of Culture: A Model with Local Convergence and Global Polarization", *Journal of Conflict Resolution* 41(2), 1997, [doi:10.1177/0022002797041002001](https://doi.org/10.1177/0022002797041002001). The code here is a new implementation of it. The grid sizes and numbers of traits and values were chosen for this test.

Run times are between one and a half and fifteen minutes per script on an 8-core laptop. A rerun gives the same numbers; only the reported run times, and the order of tied rows in one table file, differ.
