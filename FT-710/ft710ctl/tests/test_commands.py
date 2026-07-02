import asyncio

import pytest

from ft710ctl.radio.commands import Radio
from tests.fake_serial import FakeSerial


async def test_set_span_writes_and_reads_back():
    fs = FakeSerial()
    fs.on(b"SS05;", b"SS0560000;")
    radio = Radio(factory=lambda: fs, write_gap_s=0)
    await radio.start()
    await radio.set_span_khz(100)
    await asyncio.sleep(0.05)
    assert radio.state.scope.span_khz == 100
    await radio.stop()


async def test_set_span_invalid_raises_before_sending():
    fs = FakeSerial()
    radio = Radio(factory=lambda: fs, write_gap_s=0)
    await radio.start()
    with pytest.raises(ValueError):
        await radio.set_span_khz(3)
    assert fs.writes == []  # validation happens pre-wire
    await radio.stop()


async def test_stop_awaits_consumer_cleanup():
    fs = FakeSerial()
    radio = Radio(factory=lambda: fs, write_gap_s=0)
    await radio.start()
    consumer = radio._consumer  # capture before stop() nulls it
    await radio.stop()
    assert consumer.done()
    assert radio._consumer is None


# ---------- SS sub-function verbs (scope panel) ----------


async def test_set_ref_level_db_round_trip():
    fs = FakeSerial()
    fs.on(b"SS04;", b"SS04-05.5;")
    radio = Radio(factory=lambda: fs, write_gap_s=0)
    await radio.start()
    await radio.set_ref_level_db(-5.5)
    await asyncio.sleep(0.05)
    assert radio.state.scope.ref_level_db == -5.5
    await radio.stop()


async def test_set_ref_level_db_invalid_no_writes():
    fs = FakeSerial()
    radio = Radio(factory=lambda: fs, write_gap_s=0)
    await radio.start()
    with pytest.raises(ValueError):
        await radio.set_ref_level_db(31.0)
    assert fs.writes == []
    await radio.stop()


async def test_set_scope_mode_round_trip():
    from ft710ctl.radio import protocol
    fs = FakeSerial()
    fs.on(b"SS06;", b"SS0640000;")
    radio = Radio(factory=lambda: fs, write_gap_s=0)
    await radio.start()
    await radio.set_scope_mode(protocol.ScopeMode.WF_CENTER_NORMAL)
    await asyncio.sleep(0.05)
    assert radio.state.scope.mode == protocol.ScopeMode.WF_CENTER_NORMAL
    await radio.stop()


async def test_set_scope_mode_non_enum_no_writes():
    fs = FakeSerial()
    radio = Radio(factory=lambda: fs, write_gap_s=0)
    await radio.start()
    with pytest.raises(TypeError):
        await radio.set_scope_mode("WF_CENTER_NORMAL")
    assert fs.writes == []
    await radio.stop()


async def test_set_scope_speed_round_trip():
    from ft710ctl.radio import protocol
    fs = FakeSerial()
    fs.on(b"SS00;", b"SS0020000;")  # FAST1
    radio = Radio(factory=lambda: fs, write_gap_s=0)
    await radio.start()
    await radio.set_scope_speed(protocol.ScopeSpeed.FAST1)
    await asyncio.sleep(0.05)
    assert radio.state.scope.speed == protocol.ScopeSpeed.FAST1
    await radio.stop()


async def test_set_scope_speed_non_enum_no_writes():
    fs = FakeSerial()
    radio = Radio(factory=lambda: fs, write_gap_s=0)
    await radio.start()
    with pytest.raises(TypeError):
        await radio.set_scope_speed("FAST1")
    assert fs.writes == []
    await radio.stop()


async def test_set_scope_peak_round_trip():
    from ft710ctl.radio import protocol
    fs = FakeSerial()
    fs.on(b"SS01;", b"SS0120000;")  # LV3
    radio = Radio(factory=lambda: fs, write_gap_s=0)
    await radio.start()
    await radio.set_scope_peak(protocol.ScopePeak.LV3)
    await asyncio.sleep(0.05)
    assert radio.state.scope.peak == protocol.ScopePeak.LV3
    await radio.stop()


async def test_set_scope_peak_non_enum_no_writes():
    fs = FakeSerial()
    radio = Radio(factory=lambda: fs, write_gap_s=0)
    await radio.start()
    with pytest.raises(TypeError):
        await radio.set_scope_peak("LV3")
    assert fs.writes == []
    await radio.stop()


async def test_set_scope_marker_on_round_trip():
    fs = FakeSerial()
    fs.on(b"SS02;", b"SS0210000;")
    radio = Radio(factory=lambda: fs, write_gap_s=0)
    await radio.start()
    await radio.set_scope_marker(True)
    await asyncio.sleep(0.05)
    assert radio.state.scope.marker is True
    await radio.stop()


async def test_set_scope_marker_off_round_trip():
    fs = FakeSerial()
    fs.on(b"SS02;", b"SS0200000;")
    radio = Radio(factory=lambda: fs, write_gap_s=0)
    await radio.start()
    await radio.set_scope_marker(False)
    await asyncio.sleep(0.05)
    assert radio.state.scope.marker is False
    await radio.stop()


async def test_set_scope_color_round_trip():
    fs = FakeSerial()
    fs.on(b"SS03;", b"SS0340000;")  # color 5 (digit "4")
    radio = Radio(factory=lambda: fs, write_gap_s=0)
    await radio.start()
    await radio.set_scope_color(5)
    await asyncio.sleep(0.05)
    assert radio.state.scope.color == 5
    await radio.stop()


async def test_set_scope_color_invalid_no_writes():
    fs = FakeSerial()
    radio = Radio(factory=lambda: fs, write_gap_s=0)
    await radio.start()
    with pytest.raises(ValueError):
        await radio.set_scope_color(12)
    assert fs.writes == []
    await radio.stop()


async def test_set_af_fft_att_round_trip():
    fs = FakeSerial()
    fs.on(b"SS07;", b"SS0710000;")  # AF-FFT ATT=10dB, OSC ATT=0, time=0
    radio = Radio(factory=lambda: fs, write_gap_s=0)
    await radio.start()
    await radio.set_af_fft_att(1)
    await asyncio.sleep(0.05)
    assert fs.writes[0] == b"SS0710000;"
    assert radio.state.scope.af_fft.afft_att == 1
    await radio.stop()


async def test_set_af_fft_osc_verbs_carry_current_state():
    # Setting one SS07 field must not clobber the others: the frame carries
    # the current state values for the two untouched fields.
    fs = FakeSerial()
    radio = Radio(factory=lambda: fs, write_gap_s=0)
    await radio.start()
    # Seed state as if the radio had reported ATT=20dB / OSC ATT=10dB / 30ms.
    await fs.push(b"SS0721300;")
    await asyncio.sleep(0.05)
    await radio.set_af_fft_osc_time(5)
    await asyncio.sleep(0.05)
    assert fs.writes[0] == b"SS0721500;"
    await radio.stop()


async def test_set_af_fft_osc_att_invalid_no_writes():
    fs = FakeSerial()
    radio = Radio(factory=lambda: fs, write_gap_s=0)
    await radio.start()
    with pytest.raises(ValueError):
        await radio.set_af_fft_osc_att(3)
    assert fs.writes == []
    await radio.stop()


# ---------- VFO, mode, band, swap, split ----------


async def test_set_vfo_a_round_trip():
    fs = FakeSerial()
    fs.on(b"FA;", b"FA014250000;")
    radio = Radio(factory=lambda: fs, write_gap_s=0)
    await radio.start()
    await radio.set_vfo_a_hz(14_250_000)
    await asyncio.sleep(0.05)
    assert radio.state.tuning.vfo_a_hz == 14_250_000
    await radio.stop()


async def test_set_vfo_a_invalid_no_writes():
    fs = FakeSerial()
    radio = Radio(factory=lambda: fs, write_gap_s=0)
    await radio.start()
    with pytest.raises(ValueError):
        await radio.set_vfo_a_hz(20_000)
    assert fs.writes == []
    await radio.stop()


async def test_set_vfo_b_round_trip():
    fs = FakeSerial()
    fs.on(b"FB;", b"FB007074000;")
    radio = Radio(factory=lambda: fs, write_gap_s=0)
    await radio.start()
    await radio.set_vfo_b_hz(7_074_000)
    await asyncio.sleep(0.05)
    assert radio.state.tuning.vfo_b_hz == 7_074_000
    await radio.stop()


async def test_set_vfo_b_invalid_no_writes():
    fs = FakeSerial()
    radio = Radio(factory=lambda: fs, write_gap_s=0)
    await radio.start()
    with pytest.raises(ValueError):
        await radio.set_vfo_b_hz(80_000_000)
    assert fs.writes == []
    await radio.stop()


async def test_set_mode_round_trip():
    from ft710ctl.radio import protocol
    fs = FakeSerial()
    fs.on(b"MD0;", b"MD02;")  # USB
    radio = Radio(factory=lambda: fs, write_gap_s=0)
    await radio.start()
    await radio.set_mode(protocol.OperatingMode.USB)
    await asyncio.sleep(0.05)
    assert radio.state.tuning.mode == protocol.OperatingMode.USB
    await radio.stop()


async def test_set_mode_non_enum_no_writes():
    fs = FakeSerial()
    radio = Radio(factory=lambda: fs, write_gap_s=0)
    await radio.start()
    with pytest.raises(TypeError):
        await radio.set_mode("USB")
    assert fs.writes == []
    await radio.stop()


async def test_set_band_writes_bytes_and_reads_back_tuning():
    # BS has no Read form, but changing band moves VFO/mode/split state;
    # the setter must refresh those explicitly.
    from ft710ctl.radio import protocol
    fs = FakeSerial()
    radio = Radio(factory=lambda: fs, write_gap_s=0)
    await radio.start()
    await radio.set_band(protocol.Band.M20)
    await asyncio.sleep(0.05)
    assert fs.writes == [b"BS05;", b"FA;", b"FB;", b"MD0;", b"ST;"]
    await radio.stop()


async def test_set_band_non_enum_no_writes():
    fs = FakeSerial()
    radio = Radio(factory=lambda: fs, write_gap_s=0)
    await radio.start()
    with pytest.raises(TypeError):
        await radio.set_band("M20")
    assert fs.writes == []
    await radio.stop()


async def test_swap_vfo_reads_back_tuning():
    # SV has no Read form; both VFOs and mode change, so read them back.
    fs = FakeSerial()
    fs.on(b"FA;", b"FA007074000;")
    fs.on(b"FB;", b"FB014250000;")
    radio = Radio(factory=lambda: fs, write_gap_s=0)
    await radio.start()
    await radio.swap_vfo()
    await asyncio.sleep(0.05)
    assert fs.writes == [b"SV;", b"FA;", b"FB;", b"MD0;"]
    assert radio.state.tuning.vfo_a_hz == 7_074_000
    assert radio.state.tuning.vfo_b_hz == 14_250_000
    await radio.stop()


async def test_set_split_on_round_trip():
    fs = FakeSerial()
    fs.on(b"ST;", b"ST1;")
    radio = Radio(factory=lambda: fs, write_gap_s=0)
    await radio.start()
    await radio.set_split(True)
    await asyncio.sleep(0.05)
    assert radio.state.tuning.split is True
    await radio.stop()


async def test_set_split_off_round_trip():
    fs = FakeSerial()
    fs.on(b"ST;", b"ST0;")
    radio = Radio(factory=lambda: fs, write_gap_s=0)
    await radio.start()
    await radio.set_split(False)
    await asyncio.sleep(0.05)
    assert radio.state.tuning.split is False
    await radio.stop()


# ---------- RX DSP ----------


async def test_set_preamp_round_trip():
    from ft710ctl.radio import protocol
    fs = FakeSerial()
    fs.on(b"PA0;", b"PA01;")
    radio = Radio(factory=lambda: fs, write_gap_s=0)
    await radio.start()
    await radio.set_preamp(protocol.Preamp.AMP1)
    await asyncio.sleep(0.05)
    assert radio.state.rx.preamp == protocol.Preamp.AMP1
    await radio.stop()


async def test_set_preamp_non_enum_no_writes():
    fs = FakeSerial()
    radio = Radio(factory=lambda: fs, write_gap_s=0)
    await radio.start()
    with pytest.raises(TypeError):
        await radio.set_preamp("AMP1")
    assert fs.writes == []
    await radio.stop()


async def test_set_attenuator_round_trip():
    from ft710ctl.radio import protocol
    fs = FakeSerial()
    fs.on(b"RA0;", b"RA02;")
    radio = Radio(factory=lambda: fs, write_gap_s=0)
    await radio.start()
    await radio.set_attenuator(protocol.Attenuator.DB12)
    await asyncio.sleep(0.05)
    assert radio.state.rx.attenuator == protocol.Attenuator.DB12
    await radio.stop()


async def test_set_attenuator_non_enum_no_writes():
    fs = FakeSerial()
    radio = Radio(factory=lambda: fs, write_gap_s=0)
    await radio.start()
    with pytest.raises(TypeError):
        await radio.set_attenuator("DB12")
    assert fs.writes == []
    await radio.stop()


async def test_set_agc_round_trip():
    from ft710ctl.radio import protocol
    fs = FakeSerial()
    fs.on(b"GT0;", b"GT04;")  # Set AUTO → Answer AUTO-FAST (4)
    radio = Radio(factory=lambda: fs, write_gap_s=0)
    await radio.start()
    await radio.set_agc(protocol.AgcSet.AUTO)
    await asyncio.sleep(0.05)
    assert radio.state.rx.agc == protocol.AgcReport.AUTO_FAST
    await radio.stop()


async def test_set_agc_non_enum_no_writes():
    fs = FakeSerial()
    radio = Radio(factory=lambda: fs, write_gap_s=0)
    await radio.start()
    with pytest.raises(TypeError):
        await radio.set_agc("AUTO")
    assert fs.writes == []
    await radio.stop()


async def test_set_nb_on_round_trip():
    fs = FakeSerial()
    fs.on(b"NB0;", b"NB01;")
    radio = Radio(factory=lambda: fs, write_gap_s=0)
    await radio.start()
    await radio.set_nb(True)
    await asyncio.sleep(0.05)
    assert radio.state.rx.nb_enabled is True
    await radio.stop()


async def test_set_nb_off_round_trip():
    fs = FakeSerial()
    fs.on(b"NB0;", b"NB00;")
    radio = Radio(factory=lambda: fs, write_gap_s=0)
    await radio.start()
    await radio.set_nb(False)
    await asyncio.sleep(0.05)
    assert radio.state.rx.nb_enabled is False
    await radio.stop()


async def test_set_nb_level_round_trip():
    fs = FakeSerial()
    fs.on(b"NL0;", b"NL0005;")
    radio = Radio(factory=lambda: fs, write_gap_s=0)
    await radio.start()
    await radio.set_nb_level(5)
    await asyncio.sleep(0.05)
    assert radio.state.rx.nb_level == 5
    await radio.stop()


async def test_set_nb_level_invalid_no_writes():
    fs = FakeSerial()
    radio = Radio(factory=lambda: fs, write_gap_s=0)
    await radio.start()
    with pytest.raises(ValueError):
        await radio.set_nb_level(11)
    assert fs.writes == []
    await radio.stop()


async def test_set_nr_on_round_trip():
    fs = FakeSerial()
    fs.on(b"NR0;", b"NR01;")
    radio = Radio(factory=lambda: fs, write_gap_s=0)
    await radio.start()
    await radio.set_nr(True)
    await asyncio.sleep(0.05)
    assert radio.state.rx.nr_enabled is True
    await radio.stop()


async def test_set_nr_off_round_trip():
    fs = FakeSerial()
    fs.on(b"NR0;", b"NR00;")
    radio = Radio(factory=lambda: fs, write_gap_s=0)
    await radio.start()
    await radio.set_nr(False)
    await asyncio.sleep(0.05)
    assert radio.state.rx.nr_enabled is False
    await radio.stop()


async def test_set_nr_level_round_trip():
    fs = FakeSerial()
    fs.on(b"RL0;", b"RL010;")
    radio = Radio(factory=lambda: fs, write_gap_s=0)
    await radio.start()
    await radio.set_nr_level(10)
    await asyncio.sleep(0.05)
    assert radio.state.rx.nr_level == 10
    await radio.stop()


async def test_set_nr_level_invalid_no_writes():
    fs = FakeSerial()
    radio = Radio(factory=lambda: fs, write_gap_s=0)
    await radio.start()
    with pytest.raises(ValueError):
        await radio.set_nr_level(0)
    assert fs.writes == []
    await radio.stop()


async def test_set_manual_notch_on_round_trip():
    fs = FakeSerial()
    fs.on(b"BP00;", b"BP00001;")
    radio = Radio(factory=lambda: fs, write_gap_s=0)
    await radio.start()
    await radio.set_manual_notch(True)
    await asyncio.sleep(0.05)
    assert radio.state.rx.manual_notch_enabled is True
    await radio.stop()


async def test_set_manual_notch_off_round_trip():
    fs = FakeSerial()
    fs.on(b"BP00;", b"BP00000;")
    radio = Radio(factory=lambda: fs, write_gap_s=0)
    await radio.start()
    await radio.set_manual_notch(False)
    await asyncio.sleep(0.05)
    assert radio.state.rx.manual_notch_enabled is False
    await radio.stop()


async def test_set_manual_notch_freq_round_trip():
    fs = FakeSerial()
    fs.on(b"BP01;", b"BP01150;")  # 1500 Hz
    radio = Radio(factory=lambda: fs, write_gap_s=0)
    await radio.start()
    await radio.set_manual_notch_freq_hz(1500)
    await asyncio.sleep(0.05)
    assert radio.state.rx.manual_notch_freq_hz == 1500
    await radio.stop()


async def test_set_manual_notch_freq_invalid_no_writes():
    fs = FakeSerial()
    radio = Radio(factory=lambda: fs, write_gap_s=0)
    await radio.start()
    with pytest.raises(ValueError):
        await radio.set_manual_notch_freq_hz(5)
    assert fs.writes == []
    await radio.stop()


async def test_set_auto_notch_on_round_trip():
    fs = FakeSerial()
    fs.on(b"BC0;", b"BC01;")
    radio = Radio(factory=lambda: fs, write_gap_s=0)
    await radio.start()
    await radio.set_auto_notch(True)
    await asyncio.sleep(0.05)
    assert radio.state.rx.auto_notch_enabled is True
    await radio.stop()


async def test_set_auto_notch_off_round_trip():
    fs = FakeSerial()
    fs.on(b"BC0;", b"BC00;")
    radio = Radio(factory=lambda: fs, write_gap_s=0)
    await radio.start()
    await radio.set_auto_notch(False)
    await asyncio.sleep(0.05)
    assert radio.state.rx.auto_notch_enabled is False
    await radio.stop()


async def test_set_contour_on_round_trip():
    fs = FakeSerial()
    fs.on(b"CO00;", b"CO000001;")
    radio = Radio(factory=lambda: fs, write_gap_s=0)
    await radio.start()
    await radio.set_contour(True)
    await asyncio.sleep(0.05)
    assert radio.state.rx.contour_enabled is True
    await radio.stop()


async def test_set_contour_off_round_trip():
    fs = FakeSerial()
    fs.on(b"CO00;", b"CO000000;")
    radio = Radio(factory=lambda: fs, write_gap_s=0)
    await radio.start()
    await radio.set_contour(False)
    await asyncio.sleep(0.05)
    assert radio.state.rx.contour_enabled is False
    await radio.stop()


async def test_set_contour_freq_round_trip():
    fs = FakeSerial()
    fs.on(b"CO01;", b"CO011500;")
    radio = Radio(factory=lambda: fs, write_gap_s=0)
    await radio.start()
    await radio.set_contour_freq_hz(1500)
    await asyncio.sleep(0.05)
    assert radio.state.rx.contour_freq_hz == 1500
    await radio.stop()


async def test_set_contour_freq_invalid_no_writes():
    fs = FakeSerial()
    radio = Radio(factory=lambda: fs, write_gap_s=0)
    await radio.start()
    with pytest.raises(ValueError):
        await radio.set_contour_freq_hz(3201)
    assert fs.writes == []
    await radio.stop()


async def test_set_apf_on_round_trip():
    fs = FakeSerial()
    fs.on(b"CO02;", b"CO020001;")
    radio = Radio(factory=lambda: fs, write_gap_s=0)
    await radio.start()
    await radio.set_apf(True)
    await asyncio.sleep(0.05)
    assert radio.state.rx.apf_enabled is True
    await radio.stop()


async def test_set_apf_off_round_trip():
    fs = FakeSerial()
    fs.on(b"CO02;", b"CO020000;")
    radio = Radio(factory=lambda: fs, write_gap_s=0)
    await radio.start()
    await radio.set_apf(False)
    await asyncio.sleep(0.05)
    assert radio.state.rx.apf_enabled is False
    await radio.stop()


async def test_set_apf_freq_round_trip():
    fs = FakeSerial()
    fs.on(b"CO03;", b"CO030025;")  # 0 Hz center
    radio = Radio(factory=lambda: fs, write_gap_s=0)
    await radio.start()
    await radio.set_apf_freq_hz(0)
    await asyncio.sleep(0.05)
    assert radio.state.rx.apf_freq_hz == 0
    await radio.stop()


async def test_set_apf_freq_invalid_no_writes():
    fs = FakeSerial()
    radio = Radio(factory=lambda: fs, write_gap_s=0)
    await radio.start()
    with pytest.raises(ValueError):
        await radio.set_apf_freq_hz(300)
    assert fs.writes == []
    await radio.stop()


async def test_set_if_shift_round_trip():
    fs = FakeSerial()
    fs.on(b"IS0;", b"IS00+1000;")
    radio = Radio(factory=lambda: fs, write_gap_s=0)
    await radio.start()
    await radio.set_if_shift_hz(1000)
    await asyncio.sleep(0.05)
    assert radio.state.rx.if_shift_hz == 1000
    await radio.stop()


async def test_set_if_shift_invalid_no_writes():
    fs = FakeSerial()
    radio = Radio(factory=lambda: fs, write_gap_s=0)
    await radio.start()
    with pytest.raises(ValueError):
        await radio.set_if_shift_hz(15)
    assert fs.writes == []
    await radio.stop()


async def test_set_filter_width_round_trip():
    fs = FakeSerial()
    fs.on(b"SH0;", b"SH0010;")
    radio = Radio(factory=lambda: fs, write_gap_s=0)
    await radio.start()
    await radio.set_filter_width(10)
    await asyncio.sleep(0.05)
    assert radio.state.rx.filter_width_index == 10
    await radio.stop()


async def test_set_filter_width_invalid_no_writes():
    fs = FakeSerial()
    radio = Radio(factory=lambda: fs, write_gap_s=0)
    await radio.start()
    with pytest.raises(ValueError):
        await radio.set_filter_width(24)
    assert fs.writes == []
    await radio.stop()


# ---------- AF / RF gain + CLAR ----------


async def test_set_af_gain_round_trip():
    fs = FakeSerial()
    fs.on(b"AG0;", b"AG0128;")
    radio = Radio(factory=lambda: fs, write_gap_s=0)
    await radio.start()
    await radio.set_af_gain(128)
    await asyncio.sleep(0.05)
    assert radio.state.meters.af_gain == 128
    await radio.stop()


async def test_set_af_gain_invalid_no_writes():
    fs = FakeSerial()
    radio = Radio(factory=lambda: fs, write_gap_s=0)
    await radio.start()
    with pytest.raises(ValueError):
        await radio.set_af_gain(256)
    assert fs.writes == []
    await radio.stop()


async def test_set_rf_gain_round_trip():
    fs = FakeSerial()
    fs.on(b"RG0;", b"RG0200;")
    radio = Radio(factory=lambda: fs, write_gap_s=0)
    await radio.start()
    await radio.set_rf_gain(200)
    await asyncio.sleep(0.05)
    assert radio.state.meters.rf_gain == 200
    await radio.stop()


async def test_set_rf_gain_invalid_no_writes():
    fs = FakeSerial()
    radio = Radio(factory=lambda: fs, write_gap_s=0)
    await radio.start()
    with pytest.raises(ValueError):
        await radio.set_rf_gain(256)
    assert fs.writes == []
    await radio.stop()


async def test_set_rx_clar_on_round_trip():
    fs = FakeSerial()
    fs.on(b"CF000;", b"CF00010000;")
    radio = Radio(factory=lambda: fs, write_gap_s=0)
    await radio.start()
    await radio.set_rx_clar(True)
    await asyncio.sleep(0.05)
    assert radio.state.tuning.clar_rx_enabled is True
    assert radio.state.tuning.clar_tx_enabled is False
    await radio.stop()


async def test_set_rx_clar_off_round_trip():
    fs = FakeSerial()
    fs.on(b"CF000;", b"CF00000000;")
    radio = Radio(factory=lambda: fs, write_gap_s=0)
    await radio.start()
    await radio.set_rx_clar(False)
    await asyncio.sleep(0.05)
    assert radio.state.tuning.clar_rx_enabled is False
    await radio.stop()


# ---------- snapshot + broadcast ----------


async def test_snapshot_issues_every_v1_read():
    fs = FakeSerial()
    radio = Radio(factory=lambda: fs, write_gap_s=0)
    await radio.start()
    await radio.snapshot()
    await asyncio.sleep(0.05)
    expected = [
        b"SS05;", b"SS04;", b"SS06;", b"SS00;", b"SS01;", b"SS02;", b"SS03;", b"SS07;",
        b"FA;", b"FB;", b"MD0;", b"ST;",
        b"PA0;", b"RA0;", b"GT0;",
        b"NB0;", b"NL0;", b"NR0;", b"RL0;",
        b"BP00;", b"BP01;",
        b"BC0;",
        b"CO00;", b"CO01;", b"CO02;", b"CO03;",
        b"IS0;", b"SH0;",
        b"SM0;", b"AG0;", b"RG0;",
        b"CF000;",
    ]
    for frame in expected:
        assert frame in fs.writes, f"snapshot missing read: {frame}"
    await radio.stop()


async def test_snapshot_is_sequenced_not_parallel():
    """Each read is sent in order; the writer drains the queue serially."""
    fs = FakeSerial()
    radio = Radio(factory=lambda: fs, write_gap_s=0.005)
    await radio.start()
    await radio.snapshot()
    await asyncio.sleep(0.5)  # let writer drain with 5 ms gap × 32 reads
    assert fs.writes[0] == b"SS05;"
    await radio.stop()


async def test_state_change_publishes_to_subscriber():
    fs = FakeSerial()
    radio = Radio(factory=lambda: fs, write_gap_s=0)
    received: list[dict] = []
    radio.subscribe(received.append)
    await radio.start()
    await fs.push(b"SS0560000;")
    await asyncio.sleep(0.05)
    assert received == [{"field": "scope.span_khz", "value": 100}]
    await radio.stop()


async def test_unknown_ring_records_unparseable_frames():
    fs = FakeSerial()
    radio = Radio(factory=lambda: fs, write_gap_s=0)
    await radio.start()
    await fs.push(b"ZZ0;")
    await fs.push(b"\xff\xfe;")
    await asyncio.sleep(0.05)
    assert len(radio.unknown_frames) == 2
    assert radio.unknown_frames[0]["hex"] == b"ZZ0;".hex()
    assert radio.unknown_frames[1]["hex"] == b"\xff\xfe;".hex()
    await radio.stop()


async def test_unknown_ring_caps_at_max_size():
    from ft710ctl.radio.commands import UNKNOWN_RING_SIZE

    fs = FakeSerial()
    radio = Radio(factory=lambda: fs, write_gap_s=0)
    await radio.start()
    # Push one more than the cap; oldest must be evicted.
    for i in range(UNKNOWN_RING_SIZE + 1):
        await fs.push(f"ZZ{i:03d};".encode("ascii"))
    await asyncio.sleep(0.1)
    assert len(radio.unknown_frames) == UNKNOWN_RING_SIZE
    await radio.stop()


# ---------- reconnect ----------


async def test_reconnect_after_write_fault():
    """Writer fault → port_state disconnected → reopen → snapshot → connected."""
    fs_broken = FakeSerial()
    fs_broken.raise_on_next_write = IOError("simulated unplug")
    fs_fresh = FakeSerial()
    fs_fresh.on(b"FA;", b"FA014250000;")  # answers the reconnect probe
    serials = iter([fs_broken, fs_fresh])
    radio = Radio(
        factory=lambda: next(serials),
        write_gap_s=0,
        reconnect_s=0.02,
    )
    transitions: list[str] = []
    radio.add_port_listener(transitions.append)
    await radio.start()
    assert radio.port_state == "connected"

    # Trigger the writer fault by enqueuing a frame.
    await radio.port.send(b"FA;")
    # Let the fault propagate + reconnect cycle run.
    await asyncio.sleep(0.2)

    assert radio.port_state == "connected"
    # Snapshot ran on the fresh serial after reopen.
    assert b"SS05;" in fs_fresh.writes, "reconnect should have snapshotted on fs_fresh"
    # Full transition record (before stop): connected → disconnected → connected.
    assert transitions == ["connected", "disconnected", "connected"]

    await radio.stop()
    # stop appends one final disconnected transition.
    assert transitions[-1] == "disconnected"


async def test_reconnect_loop_keeps_retrying_until_reopen_succeeds():
    """If reopen() fails the first time, the loop tries again."""
    fs_broken = FakeSerial()
    fs_broken.raise_on_next_write = IOError("simulated unplug")
    fs_fresh = FakeSerial()
    fs_fresh.on(b"FA;", b"FA014250000;")  # answers the reconnect probe
    attempts: list[int] = []

    def factory():
        attempts.append(1)
        # First call (start): broken serial.
        # Second call (first reopen): a serial that immediately fails open.
        # Third call (second reopen): fresh working serial.
        if len(attempts) == 1:
            return fs_broken
        if len(attempts) == 2:
            failing = FakeSerial()
            failing.raise_on_next_write = IOError("still unplugged")
            return failing
        return fs_fresh

    radio = Radio(factory=factory, write_gap_s=0, reconnect_s=0.02, probe_timeout_s=0.05)
    await radio.start()
    await radio.port.send(b"FA;")  # trigger first fault
    await asyncio.sleep(0.5)  # allow multiple reconnect iterations

    assert radio.port_state == "connected"
    assert len(attempts) >= 3
    await radio.stop()


async def test_reconnect_stays_disconnected_until_radio_answers():
    """A port that opens but never answers must not flip the banner green.

    With a lazily-opening serial (the real backend), reopen() always
    "succeeds" even with the USB cable unplugged; only an actual answer
    from the radio proves the link is back.
    """
    fs_broken = FakeSerial()
    fs_broken.raise_on_next_write = IOError("simulated unplug")
    fs_mute = FakeSerial()  # accepts writes, never answers
    fs_alive = FakeSerial()
    fs_alive.on(b"FA;", b"FA014250000;")
    serials = iter([fs_broken, fs_mute, fs_alive])
    radio = Radio(
        factory=lambda: next(serials),
        write_gap_s=0,
        reconnect_s=0.02,
        probe_timeout_s=0.05,
    )
    transitions: list[str] = []
    radio.add_port_listener(transitions.append)
    await radio.start()
    await radio.port.send(b"FA;")  # trigger the fault
    for _ in range(200):
        await asyncio.sleep(0.01)
        if radio.port_state == "connected":
            break
    assert radio.port_state == "connected"
    # The mute serial cycle must not have produced a connected flap:
    assert transitions == ["connected", "disconnected", "connected"]
    await radio.stop()


async def test_stop_during_reconnect_cleans_up():
    fs_broken = FakeSerial()
    fs_broken.raise_on_next_write = IOError("simulated unplug")

    def factory():
        return fs_broken  # always returns the broken one

    radio = Radio(factory=factory, write_gap_s=0, reconnect_s=10.0)  # long retry
    await radio.start()
    await radio.port.send(b"FA;")
    await asyncio.sleep(0.05)
    assert radio.port_state == "disconnected"
    assert radio._reconnect_task is not None
    # Calling stop while the reconnect loop is parked in sleep must cancel it.
    await radio.stop()
    assert radio._reconnect_task is None


# ---------- polling ----------


async def test_smeter_poll_enqueues_reads_and_updates_state():
    fs = FakeSerial()
    fs.on(b"SM0;", b"SM0123;")
    radio = Radio(factory=lambda: fs, write_gap_s=0, smeter_poll_s=0.01)
    await radio.start()
    await asyncio.sleep(0.1)
    assert fs.writes.count(b"SM0;") >= 2
    assert radio.state.meters.smeter_raw == 123
    await radio.stop()


async def test_status_poll_reads_tuning_and_tx_meters():
    fs = FakeSerial()
    fs.on(b"RM6;", b"RM6015000;")
    radio = Radio(factory=lambda: fs, write_gap_s=0, status_poll_s=0.01)
    await radio.start()
    await asyncio.sleep(0.1)
    for frame in (b"FA;", b"FB;", b"MD0;", b"RM4;", b"RM5;", b"RM6;"):
        assert frame in fs.writes, f"status poll should read {frame!r}"
    assert radio.state.meters.swr_raw == 15
    await radio.stop()


async def test_no_polling_by_default():
    fs = FakeSerial()
    radio = Radio(factory=lambda: fs, write_gap_s=0)
    await radio.start()
    await asyncio.sleep(0.05)
    assert fs.writes == []
    await radio.stop()


async def test_poll_survives_port_fault():
    # Polls hitting a faulted port must swallow PortClosed and keep ticking,
    # so polling resumes once the reconnect loop restores the link.
    fs = FakeSerial()
    radio = Radio(
        factory=lambda: fs, write_gap_s=0, smeter_poll_s=0.01, reconnect_s=10.0
    )
    await radio.start()
    fs.raise_on_next_write = IOError("simulated unplug")
    await radio.set_span_khz(100)  # trigger the fault
    await asyncio.sleep(0.1)
    assert radio.port_state == "disconnected"
    assert not radio._smeter_poll_task.done()
    await radio.stop()


# ---------- outstanding_reads accounting ----------


async def test_set_increments_outstanding_reads():
    fs = FakeSerial()  # no canned response → answer never arrives
    radio = Radio(factory=lambda: fs, write_gap_s=0)
    await radio.start()
    await radio.set_span_khz(100)
    await asyncio.sleep(0.05)
    # Set wrote (SS0560000;) then enqueued read (SS05;).
    # No reply, so outstanding_reads stays at 1.
    assert radio._outstanding_reads == 1
    await radio.stop()


async def test_consumed_answer_decrements_outstanding_reads():
    fs = FakeSerial()
    fs.on(b"SS05;", b"SS0560000;")
    radio = Radio(factory=lambda: fs, write_gap_s=0)
    await radio.start()
    await radio.set_span_khz(100)
    await asyncio.sleep(0.05)
    # Read was enqueued (+1), Answer was consumed (-1) → 0
    assert radio._outstanding_reads == 0
    await radio.stop()


async def test_band_setter_counts_its_read_backs():
    # BS itself has no Read form; the four tuning read-backs are counted.
    from ft710ctl.radio import protocol
    fs = FakeSerial()
    radio = Radio(factory=lambda: fs, write_gap_s=0)
    await radio.start()
    await radio.set_band(protocol.Band.M20)
    await asyncio.sleep(0.05)
    assert radio._outstanding_reads == 4
    await radio.stop()


async def test_unsolicited_frame_does_not_underflow_outstanding_reads():
    fs = FakeSerial()
    radio = Radio(factory=lambda: fs, write_gap_s=0)
    await radio.start()
    await fs.push(b"SS0560000;")  # no set was issued; not waiting for it
    await asyncio.sleep(0.05)
    assert radio._outstanding_reads == 0
    await radio.stop()


async def test_unparseable_answer_still_decrements_outstanding_reads():
    # An answer the decoder can't parse is still the answer to our read.
    # With AI off, every inbound frame settles one outstanding read; the
    # counter must not leak just because decode fell through to UnknownFrame.
    fs = FakeSerial()
    fs.on(b"SS07;", b"SS07999XX;")  # garbage answer
    radio = Radio(factory=lambda: fs, write_gap_s=0)
    await radio.start()
    await radio._enqueue_read(b"SS07;")
    await asyncio.sleep(0.05)
    assert radio._outstanding_reads == 0
    await radio.stop()


async def test_reconnect_resets_outstanding_reads():
    # Reads queued before a fault never get answers; the counter must be
    # rebuilt from zero when the port comes back, not accumulate forever.
    from ft710ctl.radio import commands
    fs = FakeSerial()
    fs.on(b"FA;", b"FA014250000;")  # answers the reconnect probe
    radio = Radio(factory=lambda: fs, write_gap_s=0, reconnect_s=0.01)
    await radio.start()
    radio._outstanding_reads = 7  # simulate reads lost in flight
    fs.raise_on_next_write = IOError("simulated unplug")
    await radio.set_span_khz(100)  # triggers the fault
    for _ in range(100):
        await asyncio.sleep(0.01)
        if radio.port_state == "connected" and radio._reconnect_task.done():
            break
    # Post-reconnect the counter counts only the fresh snapshot reads;
    # of those only FA; has a canned answer, so one is already settled.
    assert radio._outstanding_reads == len(commands._SNAPSHOT_READS) - 1
    await radio.stop()
