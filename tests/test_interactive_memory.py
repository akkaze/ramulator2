import ramulator


def make_interactive_memory():
    dram = ramulator.dram.DDR4(
        org_preset="DDR4_8Gb_x8",
        timing_preset="DDR4_2400R",
        rank=1,
    )
    controller = ramulator.controller.GenericDDR(
        dram=dram,
        scheduler=ramulator.scheduler.FRFCFS(),
        refresh_manager=ramulator.refresh_manager.AllBank(),
        row_policy=ramulator.row_policy.Open(),
        addr_mapper=ramulator.addr_mapper.RoBaRaCoCh(),
        read_buffer_size=16,
        write_buffer_size=16,
    )
    memory_system = ramulator.memory_system.GenericDRAM(
        clock_ratio=1,
        controllers=[controller],
        channel_mapper=ramulator.channel_mapper.CacheLineInterleave(),
    )
    return ramulator.InteractiveMemory(
        ramulator.frontend.External(clock_ratio=1), memory_system
    )


def test_interactive_requests_complete_with_callbacks():
    memory = make_interactive_memory()
    assert memory.tck_ns() > 0
    assert memory.send(17, 0, False, 64)
    assert memory.send(23, 64, True, 64)

    completed = []
    for _ in range(10000):
        memory.tick()
        completed.extend(memory.take_completions())
        if set(completed) == {17, 23}:
            break
    assert set(completed) == {17, 23}
    assert len(completed) == 2
    assert memory.take_completions() == []

    stats = memory.stats
    assert "frontend" in stats
    assert "memory_system" in stats
    assert isinstance(memory.stats_yaml, str)
    memory.finalize()
    memory.finalize()
