#!/bin/sh
set -eu
c++ -fPIC -std=c++17 -Ofast -march=native -shared studio.cpp -o studio.new.so
mv studio.new.so studio.so
