from ramulator.components import Component


class InteractiveMemory:
    """Cycle-driven Ramulator2 memory system for external simulators."""

    def __init__(self, frontend, memory_system):
        from ramulator._ramulator import InteractiveMemory as _CppInteractiveMemory

        fe_config = frontend.to_config() if isinstance(frontend, Component) else frontend
        ms_config = (
            memory_system.to_config() if isinstance(memory_system, Component) else memory_system
        )
        self._sim = _CppInteractiveMemory({
            "frontend": fe_config,
            "memory_system": ms_config,
        })

    def send(self, request_id, address, is_write, size_bytes):
        """Try to enqueue a request and return whether it was accepted."""
        return self._sim.send(request_id, address, is_write, size_bytes)

    def tick(self):
        """Advance the memory system by one DRAM cycle."""
        self._sim.tick()

    def take_completions(self):
        """Return and clear request IDs completed since the previous call."""
        return self._sim.take_completions()

    def tck_ns(self):
        """Return the DRAM clock period in nanoseconds."""
        return self._sim.tck_ns()

    def finalize(self):
        self._sim.finalize()

    @property
    def stats(self):
        return self._sim.get_stats()

    @property
    def stats_yaml(self):
        return self._sim.get_stats_yaml()


__all__ = ["InteractiveMemory"]
