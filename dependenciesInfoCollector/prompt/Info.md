# Dependencies Info Collector

## Input

choose progam language

## Output
According to the chosed program language, generate each 200 most propular dependencies.
Export all dependecies with its version and licenses as licenses.json

## Achieve Steps

1. read the programm languages request
2. according to programm languages search the most popular dependencies of each program language.
3. according to dependencies names, search for its newest version and licenses.
4. export as licenses.json file

## Constrains
1. licenses.json file format is like: 
[
{"Name": "lodash",
 "version": "4.17.21",
 "license": "MIT",
 "Language": "Javascript",
  },
{"Name": "lodash",
 "version": "4.17.21",
 "license": "MIT",
 "Language": "Javascript",
  }
]
1. there are c++, Java, Javascript, c#, python to choose.
## Develop Env
pythonscript


