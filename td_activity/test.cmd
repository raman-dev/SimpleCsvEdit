@echo off

del "testInputFile.csv"
prompt $_
copy "csvs\accountactivity_2026.csv" "testInputFile.csv"
set file="testInputFile.csv"
@echo on

@REM INVALID VALUE CHECK
@REM  fake file name
@REM  py csv_edit.py -f "madeup/file.xyz\puta" -func pop

@REM  @REM bad regex
@REM  py csv_edit.py -f %file% -func map -ci 0 --regexIn "TIM HORTONS*.\c][]" --regexOut "TIM HORTONS"

@REM  @REM VALID VALUE OPERATION CHECKS
@REM  @REM prepend a row
py csv_edit.py -f %file% -func prepend --rowValues date vendor withdraw deposit balance
@REM  @REM  @REM  remove the prepended row
@REM  @REM  py csv_edit.py -f %file% -func pop

@REM  map col valgues that match a regex to a particular value
@REM  py csv_edit.py -f %file% -func map -ci 1 --regexIn "TIM HORTONS(.*)" --regexOut "TIM HORTONS"

@REM  @REM  set file="testInputFile_edit.csv"
@REM  @REM  map col valgues that match a regex to a particular value
@REM  py csv_edit.py -f %file% -func map -cn vendor --regexIn "MCDONALD S(.*)" --regexOut "MCDONALD S"

@REM  @REM  pause 
py csv_edit.py -f %file% -func map -cn vendor --regexIn "ENDZIN(.*)" --replace "BET365"
@REM  py csv_edit.py -f %file% -func map -cn vendor --regexIn "BET365 ENDZIN(.*)" --regexOut "BET365"
py csv_edit.py -f %file% -func map -cn vendor --regexIn "BET365(.*)" --replace "BET365"

@REM  py csv_edit.py -f %file% -func map -cn vendor --regexIn "FOOD BASICS(.*)" --regexOut "FOOD BASICS"

@rem simplify the values remove unecessary spaces, remove numbers in the format #123, remove _[A-Z] random strings
py csv_edit.py -f %file% -func simplify

@rem replace any value tht starts with FOOD BASICS and change to just FOOD BASICS
py csv_edit.py -f %file% -func simplify --prefix "FOOD BASICS" --replace "FOOD BASICS"

@rem remove all char wrapping, strip a char from every value from front and back
py csv_edit.py -f %file% -func strip --char "\""
@echo off

prompt $p$g

@echo on
exit