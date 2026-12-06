from collections.abc import Iterable
from copy import copy

from advent.registry import register_solver
from advent.utils.graph import Vertex, print_graph
import re

_LINE_PATTERN = re.compile(r"(\d+)-(.*)")


class VertexRepository:
    def __init__(self):
        self._vertices: dict[str, Vertex] = {}

    def get_or_create(self, ident: str) -> Vertex:
        if ident not in self._vertices:
            vertex = Vertex(ident, -1, -1)
            self._vertices[ident] = vertex
        return self._vertices[ident]

    def remove(self, vertex: Vertex):
        if vertex.ident in self._vertices:
            for edge in copy(vertex.edges):
                edge.remove()
            del self._vertices[vertex.ident]
        else:
            raise KeyError(f"Cannot remove {vertex} that I don't track")

    @property
    def all(self) -> Iterable[Vertex]:
        return self._vertices.values()

    @property
    def count(self) -> int:
        return len(self._vertices)


def create_graph(puzzle_input: list[str]) -> VertexRepository:
    vertices: VertexRepository = VertexRepository()
    for line in puzzle_input:
        if match := _LINE_PATTERN.fullmatch(line):
            start_ident = match.group(1)
            start_vertex = vertices.get_or_create(start_ident)
            for end_ident in match.group(2).split(","):
                end_vertex = vertices.get_or_create(end_ident)
                start_vertex.add_bidirectional_edge(end_vertex, -1)
        else:
            raise ValueError(f"Cannot parse line {line}")

    return vertices


@register_solver(year="2026", key="6", variation="a")
def solve_a(puzzle_input: list[str], example: bool) -> None:
    """ The middle one is the one remaining when I repeatedly remove the vertices with only two edges."""
    vertices = create_graph(puzzle_input)
    while vertices.count > 1:
        print_graph(vertices.all)
        print(f"Remaining vertices: {[vertex.ident for vertex in vertices.all]}")
        corner_vertices = [vertex for vertex in vertices.all if len(vertex.edges) <= 2]
        if not corner_vertices:
            raise ValueError(f"Didn't find any corner vertices, this should be impossible: {vertices.all}")
        for vertex in corner_vertices:
            vertices.remove(vertex)
    print(f"Solution is {vertices.all}")


@register_solver(year="2026", key="6", variation="b")
def solve_b(puzzle_input: list[str], example: bool) -> None:
    print(f"Solution is TBD")
