from __future__ import annotations

import logging
from typing import Any

import matplotlib.pyplot as plt
import networkx as nx
from matplotlib.patches import Rectangle

from .msg import DependencyGraph, coerce_plan_tasks

LOGGER = logging.getLogger(__name__)


class DAGVisualizer:
    """Render hierarchical task graphs with an interactive matplotlib view."""

    def __init__(self) -> None:
        self.graph = nx.DiGraph()
        self.tasks: list[dict[str, Any]] = []
        self.color_map = {
            "Google Maps": "#1f77b4",
            "Google Flights": "#2ca02c",
            "Google Hotels": "#d62728",
            "Search Engines (SERP)": "#ff7f0e",
            "Walmart": "#004c91",
            "Target": "#cc0000",
            "Aldi": "#ff6600",
            "evaluate_data": "#28a745",
            "select_data": "#6f42c1",
            "generate_final_answers": "#fd7e14",
            "generate_structured_data": "#17a2b8",
        }

    def parse_tasks(self, task_data: dict[str, Any]) -> None:
        self.graph.clear()
        self.tasks = []

        task_specs = coerce_plan_tasks(task_data)
        self.tasks = [
            {
                "id": task.id,
                "name": task.name,
                "action": task.action,
                "parameters": task.parameters,
                "depends_on": task.depends_on,
            }
            for task in task_specs
        ]

        dep_graph = DependencyGraph(task_specs)
        for task in self.tasks:
            self.graph.add_node(task["id"], **task)

        for task_id in sorted(dep_graph.tasks_by_id):
            for upstream in dep_graph.dependencies(task_id):
                self.graph.add_edge(upstream, task_id)

        LOGGER.debug("Loaded %d tasks with %d dependencies.", len(self.tasks), self.graph.number_of_edges())

    def _get_node_color(self, task_id: str) -> str:
        action = self.graph.nodes[task_id].get("action", "")
        return self.color_map.get(action, "#808080")

    def _create_hierarchical_layout(self) -> dict[str, tuple[float, float]]:
        levels: dict[str, int] = {}
        try:
            order = list(nx.topological_sort(self.graph))
        except nx.NetworkXError:
            LOGGER.warning("Graph contains cycles; layout may be degraded.")
            order = list(self.graph.nodes())

        for node in order:
            predecessors = list(self.graph.predecessors(node))
            base_level = max((levels[pred] for pred in predecessors), default=-1)
            levels[node] = base_level + 1

        max_level = max(levels.values(), default=0)
        layout: dict[str, tuple[float, float]] = {}
        for level in range(max_level + 1):
            layer_nodes = [node for node, lvl in levels.items() if lvl == level]
            if not layer_nodes:
                continue
            count = len(layer_nodes)
            width = min(10.0, max(2.0, float(count - 1)))
            step = 0.0 if count == 1 else width / (count - 1)
            for index, node in enumerate(sorted(layer_nodes)):
                x_coord = index * step - width / 2
                y_coord = (max_level - level) * 2.5
                layout[node] = (x_coord, y_coord)
        return layout

    def _add_level_labels(self, axis: plt.Axes, positions: dict[str, tuple[float, float]]) -> None:
        if not positions:
            return
        y_levels = sorted({coord[1] for coord in positions.values()}, reverse=True)
        for index, y_value in enumerate(y_levels, start=1):
            axis.text(
                -6.0,
                y_value,
                f"Level {index}",
                fontsize=12,
                fontweight="bold",
                bbox=dict(boxstyle="round,pad=0.3", facecolor="lightblue", alpha=0.7),
                va="center",
            )
        for y_value in y_levels[:-1]:
            axis.axhline(
                y=y_value - 1.0,
                xmin=0.1,
                xmax=0.9,
                color="lightgray",
                linestyle="--",
                alpha=0.5,
                linewidth=1.0,
            )

    def _create_legend(self, axis: plt.Axes) -> None:
        actions = {task.get("action", "unknown") for task in self.tasks}
        patches = [
            Rectangle((0, 0), 1, 1, facecolor=self.color_map.get(action, "#808080"), label=action)
            for action in sorted(actions)
        ]
        if patches:
            axis.legend(handles=patches, loc="upper left", bbox_to_anchor=(1.05, 1.0))

    def _add_task_details(self, figure: plt.Figure) -> tuple[plt.Axes, plt.Axes]:
        grid = figure.add_gridspec(1, 2, width_ratios=[2, 1], hspace=0.1, wspace=0.1)
        main_axis = figure.add_subplot(grid[0, 0])
        details_axis = figure.add_subplot(grid[0, 1])
        details_axis.axis("off")

        lines: list[str] = ["[*] TASK DETAILS", "=======================", ""]
        for index, task in enumerate(self.tasks, start=1):
            name = task.get("name", "")
            action = task.get("action", "")
            deps = task.get("depends_on", [])
            lines.append(f"{index:2d}. {task['id']}")
            if name:
                lines.append(f"   {name[:35]}{'...' if len(name) > 35 else ''}")
            lines.append(f"   Action: {action}")
            if deps:
                joined = ", ".join(deps)
                lines.append(f"   Deps: {joined[:25]}{'...' if len(joined) > 25 else ''}")
            lines.append("")
        lines.append("[Scroll for more details]")

        details_axis.text(
            0.02,
            0.65,
            "\n".join(lines),
            fontsize=7,
            fontfamily="monospace",
            va="top",
            transform=details_axis.transAxes,
            bbox=dict(boxstyle="round,pad=0.8", facecolor="#f8f9fa", edgecolor="#dee2e6", alpha=0.95),
            wrap=True,
        )
        details_axis.text(
            0.5,
            0.75,
            "Task Information",
            fontsize=10,
            fontweight="bold",
            ha="center",
            transform=details_axis.transAxes,
            bbox=dict(boxstyle="round,pad=0.3", facecolor="#e9ecef", alpha=0.8),
        )
        return main_axis, details_axis

    def _attach_tooltips(
        self,
        axis: plt.Axes,
        positions: dict[str, tuple[float, float]],
    ) -> None:
        tooltip = axis.annotate(
            "",
            xy=(0, 0),
            xytext=(20, 20),
            textcoords="offset points",
            bbox=dict(boxstyle="round,pad=0.5", facecolor="yellow", alpha=0.8),
            arrowprops=dict(arrowstyle="->", connectionstyle="arc3,rad=0"),
            fontsize=10,
            ha="left",
        )
        tooltip.set_visible(False)

        def on_hover(event: Any) -> None:
            if event.inaxes != axis or event.xdata is None or event.ydata is None:
                return
            for node_id, (x_coord, y_coord) in positions.items():
                if ((event.xdata - x_coord) ** 2 + (event.ydata - y_coord) ** 2) ** 0.5 < 0.3:
                    task = self.graph.nodes[node_id]
                    name = task.get("name", "")
                    action = task.get("action", "")
                    deps = task.get("depends_on", [])
                    desc = task.get("description", "")
                    tooltip_lines = [
                        f"Task: {node_id}",
                        f"Name: {name[:50]}{'...' if len(name) > 50 else ''}",
                        f"Action: {action}",
                    ]
                    if deps:
                        joined = ", ".join(deps)
                        tooltip_lines.append(f"Dependencies: {joined[:60]}{'...' if len(joined) > 60 else ''}")
                    if desc:
                        tooltip_lines.append(f"Desc: {desc[:60]}{'...' if len(desc) > 60 else ''}")
                    tooltip.xy = (x_coord, y_coord)
                    tooltip.set_text("\n".join(tooltip_lines))
                    tooltip.set_visible(True)
                    axis.figure.canvas.draw_idle()
                    return
            if tooltip.get_visible():
                tooltip.set_visible(False)
                axis.figure.canvas.draw_idle()

        axis.figure.canvas.mpl_connect("motion_notify_event", on_hover)

    def plot_dag(
        self,
        *,
        figsize: tuple[float, float] = (12.0, 8.0),
        save_path: str | None = None,
        show_details: bool = True,
        verifier_feedback: dict[str, Any] | None = None,
        user_input: str | None = None,
        show_plot: bool = True,
    ) -> tuple[plt.Figure, plt.Axes]:
        if not self.tasks:
            raise ValueError("No tasks to visualize; call parse_tasks() first.")

        max_width, max_height = 16.0, 12.0
        width = min(figsize[0], max_width)
        height = min(figsize[1], max_height)
        figure = plt.figure(figsize=(width, height))
        if show_details:
            axis, _ = self._add_task_details(figure)
        else:
            axis = figure.add_subplot(111)

        positions = self._create_hierarchical_layout()
        colors = [self._get_node_color(node) for node in self.graph.nodes]
        nx.draw_networkx_nodes(
            self.graph,
            positions,
            node_color=colors,
            node_size=2500,
            alpha=0.9,
            ax=axis,
            edgecolors="black",
            linewidths=2,
        )
        nx.draw_networkx_edges(
            self.graph,
            positions,
            ax=axis,
            edge_color="#000000",
            arrows=True,
            arrowsize=30,
            arrowstyle="-|>",
            width=3,
            alpha=1.0,
            connectionstyle="arc3,rad=0.1",
        )
        labels = {node: node.replace("_", "\n").replace("t", "T") for node in self.graph.nodes}
        nx.draw_networkx_labels(
            self.graph,
            positions,
            labels=labels,
            font_size=9,
            font_weight="bold",
            ax=axis,
            font_color="white",
        )

        self._add_level_labels(axis, positions)
        self._create_legend(axis)
        self._attach_tooltips(axis, positions)

        subtitle = None
        if verifier_feedback and user_input:
            score = verifier_feedback.get("score", "N/A")
            feedback = verifier_feedback.get("plan_feedback", "")
            feedback = (feedback[:80] + "...") if len(feedback) > 80 else feedback
            query = (user_input[:60] + "...") if len(user_input) > 60 else user_input
            subtitle = f"Query: {query}\nVerifier Score: {score}/100 | Feedback: {feedback}"
        elif user_input:
            query = (user_input[:60] + "...") if len(user_input) > 60 else user_input
            subtitle = f"Query: {query}"

        if subtitle:
            axis.text(
                0.5,
                0.02,
                subtitle,
                transform=axis.transAxes,
                fontsize=9,
                ha="center",
                va="bottom",
                style="italic",
                alpha=0.8,
                bbox=dict(boxstyle="round,pad=0.5", facecolor="#f0f8ff", alpha=0.7),
            )

        axis.axis("off")
        if show_details:
            plt.subplots_adjust(left=0.05, right=0.95, top=0.9, bottom=0.1)
        else:
            plt.tight_layout()

        if save_path:
            try:
                figure.savefig(save_path, dpi=100, facecolor="white", edgecolor="none")
                LOGGER.info("DAG visualization saved to %s", save_path)
            except ValueError as exc:
                if "Image size" in str(exc) and "too large" in str(exc):
                    LOGGER.warning("Falling back to simplified plot due to size constraints.")
                    plt.close(figure)
                    fallback = plt.figure(figsize=(8.0, 6.0))
                    fallback_ax = fallback.add_subplot(111)
                    positions = self._create_hierarchical_layout()
                    fallback_colors = [self._get_node_color(node) for node in self.graph.nodes]
                    nx.draw_networkx_nodes(
                        self.graph,
                        positions,
                        node_color=fallback_colors,
                        node_size=2000,
                        alpha=0.9,
                        ax=fallback_ax,
                    )
                    nx.draw_networkx_edges(
                        self.graph,
                        positions,
                        ax=fallback_ax,
                        edge_color="#000000",
                        arrows=True,
                        arrowsize=20,
                    )
                    nx.draw_networkx_labels(self.graph, positions, ax=fallback_ax, font_size=8)
                    fallback_ax.set_title("DAG Visualization (Simplified)")
                    fallback_ax.axis("off")
                    fallback.savefig(save_path, dpi=72, facecolor="white")
                    return fallback, fallback_ax
                raise

        if show_plot and not save_path:
            plt.show()

        return figure, axis

    def plot_interactive_dag(
        self,
        *,
        figsize: tuple[float, float] = (16.0, 12.0),
        show_details: bool = True,
        verifier_feedback: dict[str, Any] | None = None,
        user_input: str | None = None,
    ) -> tuple[plt.Figure, plt.Axes]:
        return self.plot_dag(
            figsize=figsize,
            show_details=show_details,
            verifier_feedback=verifier_feedback,
            user_input=user_input,
            show_plot=True,
        )

    def plot(
        self,
        *,
        figsize: tuple[float, float] = (12.0, 8.0),
        save_path: str | None = None,
        title: str | None = None,
    ) -> tuple[plt.Figure, plt.Axes]:
        figure, axis = self.plot_dag(
            figsize=figsize,
            save_path=save_path,
            show_details=False,
            user_input=title,
            show_plot=save_path is None,
        )
        return figure, axis

    def analyze_dag(self) -> dict[str, Any]:
        if not self.tasks:
            return {
                "total_tasks": 0,
                "total_edges": 0,
                "is_dag": True,
                "execution_order": [],
                "parallel_groups": [],
                "level_groups": {},
                "actions": {},
            }

        try:
            execution_order = list(nx.topological_sort(self.graph))
            is_dag = True
        except nx.NetworkXError:
            execution_order = list(self.graph.nodes)
            is_dag = False

        action_counts: dict[str, int] = {}
        for task in self.tasks:
            action = task.get("action", "unknown")
            action_counts[action] = action_counts.get(action, 0) + 1

        levels = {}
        for node in execution_order:
            predecessors = list(self.graph.predecessors(node))
            base_level = max((levels[pred] for pred in predecessors), default=-1)
            levels[node] = base_level + 1

        level_groups: dict[int, list[str]] = {}
        for node, level in levels.items():
            level_groups.setdefault(level, []).append(node)

        parallel_groups = [group for group in level_groups.values() if len(group) > 1]

        return {
            "total_tasks": len(self.tasks),
            "total_edges": self.graph.number_of_edges(),
            "is_dag": is_dag,
            "execution_order": execution_order,
            "parallel_groups": parallel_groups,
            "level_groups": level_groups,
            "actions": action_counts,
        }

    def print_analysis(self) -> None:
        analysis = self.analyze_dag()
        print("\n" + "=" * 60)
        print("DAG ANALYSIS REPORT")
        print("=" * 60)
        print(f"Total Tasks: {analysis['total_tasks']}")
        print(f"Total Dependencies: {analysis['total_edges']}")
        print(f"Is Valid DAG: {analysis['is_dag']}")
        print("\nActions:")
        for action, count in analysis["actions"].items():
            print(f"  {action}: {count} tasks")
        print("\nExecution Levels (Top to Bottom):")
        for level in sorted(analysis["level_groups"].keys()):
            tasks = analysis["level_groups"][level]
            if len(tasks) > 1:
                print(f"  Level {level + 1}: {', '.join(sorted(tasks))} (Parallel)")
            else:
                print(f"  Level {level + 1}: {tasks[0]}")
        print("\nSequential Execution Order:")
        for index, task_id in enumerate(analysis["execution_order"], start=1):
            print(f"  {index:2d}. {task_id}")
        if analysis["parallel_groups"]:
            print("\nParallel Execution Opportunities:")
            for index, group in enumerate(analysis["parallel_groups"], start=1):
                print(f"  Level {index}: {', '.join(sorted(group))} ({len(group)} tasks)")
        else:
            print("\nNo parallel execution opportunities found.")


__all__ = ["DAGVisualizer"]
