for %%f in (*.csv) do (
    echo Processing "%%f"
    simple-csv-edit -f %%f -func map -cn vendor --regexIn "([0-Z])+ TFR-TO C/C" --replace "TFR-TO C/C"
)