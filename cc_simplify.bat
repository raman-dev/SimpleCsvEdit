for %%f in (*.csv) do (
    echo Processing "%%f"
    
    simple-csv-edit -f %%f -func simplify -cn vendor --prefix "MCDONALD S" --replace "MCDONALD S"
    simple-csv-edit -f %%f -func simplify -cn vendor --prefix "TIM HORTONS" --replace "TIM HORTONS"
    simple-csv-edit -f %%f -func simplify -cn vendor --prefix "FORTINOS" --replace "FORTINOS"
    simple-csv-edit -f %%f -func simplify -cn vendor --prefix "FOOD BASICS" --replace "FOOD BASICS"

    simple-csv-edit -f %%f -func simplify -cn vendor --prefix "ON.BET365" --replace "BET365"
    simple-csv-edit -f %%f -func simplify -cn vendor --prefix "ENDZIN" --replace "BET365"
    simple-csv-edit -f %%f -func simplify -cn vendor --prefix "BET 365" --replace "BET365"
    simple-csv-edit -f %%f -func simplify -cn vendor --prefix "BET365" --replace "BET365"

    simple-csv-edit -f %%f -func map -cn vendor --regexIn "([0-Z])+ TFR-TO C/C" --replace "TFR-TO C/C"
)