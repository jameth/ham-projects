from ft710ctl.radio import protocol, state


def test_apply_span_update():
    rs = state.RadioState()
    delta = rs.apply(protocol.ScopeSpanUpdate(span_khz=100))
    assert rs.scope.span_khz == 100
    assert delta == {"field": "scope.span_khz", "value": 100}


def test_apply_smeter_update():
    rs = state.RadioState()
    delta = rs.apply(protocol.SmeterUpdate(raw=128))
    assert rs.meters.smeter_raw == 128
    assert delta == {"field": "meters.smeter_raw", "value": 128}


def test_apply_meter_update():
    rs = state.RadioState()
    delta = rs.apply(protocol.MeterUpdate(kind=protocol.MeterKind.SWR, raw=42))
    assert rs.meters.swr_raw == 42
    assert delta == {"field": "meters.swr_raw", "value": 42}


def test_apply_meter_update_s_maps_to_smeter():
    # RM1 (S) lands on the same field the SM answer feeds.
    rs = state.RadioState()
    delta = rs.apply(protocol.MeterUpdate(kind=protocol.MeterKind.S, raw=99))
    assert rs.meters.smeter_raw == 99
    assert delta == {"field": "meters.smeter_raw", "value": 99}


def test_apply_af_fft_update():
    rs = state.RadioState()
    delta = rs.apply(protocol.AfFftUpdate(afft_att=2, osc_att=1, osc_time_index=3))
    assert rs.scope.af_fft.afft_att == 2
    assert rs.scope.af_fft.osc_att == 1
    assert rs.scope.af_fft.osc_time_index == 3
    assert delta == {"field": "scope.af_fft", "value": rs.scope.af_fft}


def test_apply_unknown_returns_none():
    rs = state.RadioState()
    assert rs.apply(protocol.UnknownFrame(raw=b"XX0;")) is None


def test_apply_is_idempotent():
    rs = state.RadioState()
    delta1 = rs.apply(protocol.ScopeSpanUpdate(span_khz=100))
    delta2 = rs.apply(protocol.ScopeSpanUpdate(span_khz=100))
    assert delta1 == delta2
    assert rs.scope.span_khz == 100
