CXX ?= g++
CXXFLAGS ?= -O3 -ffast-math -march=native
FLAGS = -std=c++17 -Wall -Wextra -Wno-misleading-indentation -pthread

all: lastdrop study
lastdrop: sim/lastdrop.cpp sim/drop.hpp sim/people.hpp
	$(CXX) $(FLAGS) $(CXXFLAGS) $< -o $@
study: sim/study.cpp sim/drop.hpp sim/people.hpp
	$(CXX) $(FLAGS) $(CXXFLAGS) $< -o $@
clean:
	rm -f lastdrop study
.PHONY: all clean
