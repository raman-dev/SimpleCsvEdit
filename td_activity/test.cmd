@echo off
prompt $_
copy "csvs\accountactivity_2026.csv" "testInputFile.csv"
set file="testInputFile.csv"
@echo on

@REM INVALID VALUE CHECK
@REM  fake file name
py csv_edit.py -f "madeup/file.xyz\puta" -func pop

@REM  @REM bad regex
py csv_edit.py -f %file% -func map -ci 0 --regexIn "TIM HORTONS*.\c][]" --regexOut "TIM HORTONS"

@REM  @REM VALID VALUE OPERATION CHECKS
@REM  @REM prepend a row
@REM  py csv_edit.py -f %file% -func prepend --rowValues "some row value"
@REM  @REM  remove the prepended row
@REM  py csv_edit.py -f %file% -func pop

@REM  map col valgues that match a regex to a particular value
py csv_edit.py -f %file% -func map -ci 1 --regexIn "TIM HORTONS(.*)" --regexOut "TIM HORTONS"

set file="testInputFile_edit.csv"
@REM  map col valgues that match a regex to a particular value
py csv_edit.py -f %file% -func map -ci 1 --regexIn "MCDONALD S(.*)" --regexOut "MCDONALD S"

@echo off

del "testInputFile.csv"
prompt $p$g

@echo on
exit