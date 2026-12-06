from collections.abc import Iterable, Generator, Callable
from copy import copy
from itertools import product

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


def generate_coords(vertices: VertexRepository):
    # Take one of the four corners and arbitrarily put them on 0
    corner_vertex = next(vertex for vertex in vertices.all if len(vertex.edges) <= 2)
    corner_vertex.coords = (0, 0)
    print(f"{corner_vertex=}")
    horizontal_vertex = corner_vertex.edges[0].other_vertex(corner_vertex)
    horizontal_vertex.coords = (1, 0)
    vertical_vertex = corner_vertex.edges[1].other_vertex(corner_vertex)
    vertical_vertex.coords = (0, 1)
    calculation_edge = {horizontal_vertex, vertical_vertex}
    print_graph(vertices.all)
    while any(vertex.coords == (-1, -1) for vertex in vertices.all):
        to_be_numbered: set[Vertex] = set()
        for v in calculation_edge:
            for e in v.edges:
                if e.start_vertex.coords == (-1, -1):
                    to_be_numbered.add(e.start_vertex)
                if e.end_vertex.coords == (-1, -1):
                    to_be_numbered.add(e.end_vertex)
        print(f"{to_be_numbered=}")
        if not to_be_numbered:
            print(f"{[(v.ident, v.coords) for v in vertices.all]}")
            raise ValueError("Premature end")
        for vertex in to_be_numbered:
            # Two options, either one or two adjoining vertices have coordinates
            adj_vertices = [e.other_vertex(vertex) for e in vertex.edges if e.other_vertex(vertex).coords != (-1, -1)]
            print(f"For vertex {vertex.ident}: {adj_vertices=}")
            if len(adj_vertices) == 1:
                adj_vertex = adj_vertices[0]
                if adj_vertex.coords[0] == 0:
                    vertex.coords = (0, adj_vertex.coords[1] + 1)
                elif adj_vertex.coords[1] == 0:
                    vertex.coords = (adj_vertex.coords[0] + 1, 0)
                else:
                    raise ValueError(f"Found a non-edge vertex with only one numbered adjoining vertex! {vertex} ")
            elif len(adj_vertices) == 2:
                adj_vertex_1, adj_vertex_2 = adj_vertices
                vertex.coords = max(adj_vertex_1.coords[0], adj_vertex_2.coords[0]), max(adj_vertex_1.coords[1],
                                                                                         adj_vertex_2.coords[1])
                print(f"{adj_vertex_1.coords=}, {adj_vertex_2.coords=} resulted in {vertex.coords}")
        calculation_edge = to_be_numbered


def calculate_offset(v1_coords: tuple[int, int], v2_coords: tuple[int, int], v3_coords: tuple[int, int]) -> tuple[int, int] | None:
    if v2_coords[0] + 18 == v1_coords[0] and v2_coords[0] + 27 == v3_coords[0]:
        if v1_coords[1] + 5 == v3_coords[1] and v1_coords[1] + 29 == v2_coords[1]:
            return v2_coords[0] - 29, v1_coords[1] - 30
    return None


def swap_x_y(c: tuple[int, int]) -> tuple[int, int]:
    return c[1], c[0]


def invert_x(c: tuple[int, int]) -> tuple[int, int]:
    return -1 * c[0], c[1]


def invert_y(c: tuple[int, int]) -> tuple[int, int]:
    return c[0], -1 * c[1]


def possibly_apply(f: Callable[[tuple[int, int]], tuple[int, int]], b: bool, c: tuple[int, int]):
    if b:
        return f(c)
    else:
        return c


def generate_variations(v1: Vertex, v2: Vertex, v3: Vertex, v4: Vertex) -> Generator[tuple[tuple[int, int], tuple[int, int], tuple[int, int], tuple[int, int]]]:
    for b1, b2, b3 in product([True, False], repeat=3):
        c1 = possibly_apply(invert_y, b3, possibly_apply(invert_x, b2, possibly_apply(swap_x_y, b1, v1.coords)))
        c2 = possibly_apply(invert_y, b3, possibly_apply(invert_x, b2, possibly_apply(swap_x_y, b1, v2.coords)))
        c3 = possibly_apply(invert_y, b3, possibly_apply(invert_x, b2, possibly_apply(swap_x_y, b1, v3.coords)))
        c4 = possibly_apply(invert_y, b3, possibly_apply(invert_x, b2, possibly_apply(swap_x_y, b1, v4.coords)))
        print(f"Invert y: {b3}, Invert x: {b2}, Swap x/y: {b1}")
        yield c1, c2, c3, c4


@register_solver(year="2026", key="6", variation="b")
def solve_b(puzzle_input: list[str], example: bool) -> None:
    vertices = create_graph(puzzle_input)
    generate_coords(vertices)
    print(f"{[(v.ident, v.coords) for v in vertices.all]}")

    v1 = vertices.get_or_create("1")
    v2 = vertices.get_or_create("2")
    v3 = vertices.get_or_create("3")
    v2026 = vertices.get_or_create("2026")
    print(f"Vertex 1 (on 47, 30): {v1}")
    print(f"Vertex 2 (on 29, 59): {v2}")
    print(f"Vertex 3 (on 56, 35): {v3}")
    print(f"Vertex 2026: {v2026}")

    for c1, c2, c3, c2026 in generate_variations(v1, v2, v3, v2026):
        offset = calculate_offset(c1, c2, c3)
        if offset is not None:
            print(f"Solution: {c2026[0] - offset[0]},{c2026[1] - offset[1]}, for {offset}")
