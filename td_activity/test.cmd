@echo off
prompt $_
copy "accountactivity_2026.csv" "testInputFile.csv"
set file="testInputFile.csv"
@echo on

@REM INVALID VALUE CHECK
@REM  fake file name
py csv_edit.py -f "madeup/file.xyz\puta" -func pop

@REM bad regex
py csv_edit.py -f %file% -func map -ci 0 --regexIn "TIM HORTONS*.\c][]" --regexOut "TIM HORTONS"

@REM VALID VALUE OPERATION CHECKS
@REM prepend a row
py csv_edit.py -f %file% -func prepend --rowValues "some row value"
@REM  remove the prepended row
py csv_edit.py -f %file% -func pop

@REM  map col values that match a regex to a particular value
py csv_edit.py -f %file% -func map -ci 0 --regexIn "TIM HORTONS*" --regexOut "TIM HORTONS"

@echo off

del "testInputFile.csv"
prompt $p$g

@echo on
exit
