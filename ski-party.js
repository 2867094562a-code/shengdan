/* global SnowVillageFestival */
(() => {
  'use strict';

  SnowVillageFestival.makeSkiParty = function makeSkiParty(mp, { begin, abort, gateCount }) {
    const panel = document.getElementById('ski-party');
    const status = document.getElementById('ski-party-status');
    const rows = document.getElementById('ski-party-racers');
    const places = document.getElementById('ski-party-size');
    const setup = document.getElementById('ski-party-create');
    const join = document.getElementById('ski-party-join');
    const ready = document.getElementById('ski-party-ready');
    const leave = document.getElementById('ski-party-leave');
    const start = document.getElementById('ski-party-start');
    const cancel = document.getElementById('ski-party-cancel');
    let race = null, localRace = null, clockOffset = 0, bestLag = Infinity, nextMaintenance = 0;
    let syncRequest = null;
    const mine = () => race?.racers.find(({ id }) => id === mp.myId);
    const allReady = () => race?.stage === 'waiting' && race.racers.length === race.slots && race.racers.every((r) => r.ready);
    const name = (input) => typeof input === 'string' && input.trim() ? input.trim().slice(0, 20) : '滑雪玩家';
    const now = () => Date.now() + clockOffset;
    const send = (action, data = {}) => mp.sendPacket({ type: 'ski-party', id: mp.myId, action, ...data });

    function orderedRacers() {
      const time = (r) => r.result && !r.result.dnf ? r.result.seconds + (gateCount - r.result.gates) * 2 : Infinity;
      return [...race.racers].sort((a, b) => time(a) - time(b) || String(a.id).localeCompare(String(b.id)));
    }

    function render() {
      const waiting = race?.stage === 'waiting';
      const racer = mine();
      panel.dataset.stage = race?.stage ?? '';
      setup.hidden = !mp.isHost || Boolean(race && race.stage !== 'done');
      places.disabled = !mp.isHost || (race && race.stage !== 'waiting' && race.stage !== 'done');
      if (race && race.stage !== 'done') places.value = race.slots;
      join.hidden = !waiting || !!racer || race.racers.length >= race.slots;
      ready.hidden = !waiting || !racer;
      ready.textContent = racer?.ready ? '取消准备' : '准备';
      leave.hidden = !waiting || !racer || mp.isHost;
      start.hidden = !waiting || !mp.isHost;
      start.disabled = !allReady();
      cancel.hidden = !mp.isHost || !waiting;
      rows.replaceChildren();
      if (!mp.connected) {
        status.textContent = '创建或加入联机房间后，可以和好友一起滑雪。';
        return;
      }
      if (!race) {
        status.textContent = mp.isHost ? '设置参赛名额并开放报名。' : '等待房主开放多人赛。';
        return;
      }
      const doneCount = race.racers.filter((r) => r.result).length;
      const readyCount = race.racers.filter((r) => r.ready).length;
      status.textContent = waiting ? `已报名 ${race.racers.length}/${race.slots} 人 · 已准备 ${readyCount}/${race.slots}`
        : race.stage === 'done' ? '赛事结束 · 漏过一道旗门加罚 2 秒' : `赛事进行中 · ${doneCount}/${race.racers.length} 人已提交结果`;
      let rank = 0;
      for (const r of waiting ? race.racers : orderedRacers()) {
        const li = document.createElement('li');
        const result = r.result;
        if (result && !result.dnf) {
          const scored = result.seconds + (gateCount - result.gates) * 2;
          li.textContent = `${++rank}. ${r.nick} · ${scored.toFixed(2)} 秒 · ${result.gates}/${gateCount} 门`;
        } else {
          li.textContent = `${r.nick} · ${result ? '退出比赛' : waiting ? (r.ready ? '已准备' : '等待准备') : '滑行中'}`;
        }
        rows.appendChild(li);
      }
    }

    function acceptCurrentRace() {
      const racer = mine();
      if (race?.stage !== 'racing' || !racer || racer.result || localRace === race.id) return;
      const lane = race.racers.indexOf(racer);
      localRace = race.id;
      begin({ id: race.id, startAt: race.startAt, lane, racers: race.slots });
    }

    function publish() {
      race.rev++;
      if (race.stage === 'racing' && race.racers.every((r) => r.result)) race.stage = 'done';
      send('state', { race });
      render();
      acceptCurrentRace();
    }

    function hostCommand(action, id, payload) {
      if (!race || race.id !== payload.raceId) return;
      const racer = race.racers.find((r) => r.id === id);
      if (race.stage === 'waiting') {
        if (action === 'join' && !racer && race.racers.length < race.slots) {
          race.racers.push({ id, nick: name(payload.nick), ready: false, result: null });
        } else if (action === 'ready' && racer && racer.ready !== (payload.ready === true)) {
          racer.ready = payload.ready === true;
        } else if (action === 'leave' && racer && id !== mp.myId) {
          race.racers.splice(race.racers.indexOf(racer), 1);
        } else return;
        publish();
      } else if (race.stage === 'racing' && racer && !racer.result) {
        if (action === 'leave') racer.result = { dnf: true };
        else if (action === 'result' && Number.isFinite(payload.seconds) && payload.seconds >= 10 &&
                 payload.seconds <= 160 && Number.isInteger(payload.gates) && payload.gates >= 0 && payload.gates <= gateCount) {
          racer.result = { seconds: payload.seconds, gates: payload.gates };
        } else return;
        publish();
      }
    }

    function command(action, data = {}) {
      if (!race) return;
      const payload = { raceId: race.id, ...data };
      if (mp.isHost) hostCommand(action, mp.myId, payload);
      else send(action, payload);
    }

    function create() {
      if (!mp.isHost || (race && race.stage !== 'done')) return;
      race = {
        id: `${mp.myId}-${Date.now()}`, rev: 0, slots: Number(places.value), stage: 'waiting', startAt: 0,
        racers: [{ id: mp.myId, nick: name(mp.myNick), ready: false, result: null }]
      };
      publish();
    }

    setup.addEventListener('click', create);
    places.addEventListener('change', () => {
      if (!mp.isHost || race?.stage !== 'waiting') return;
      race.slots = Math.max(race.racers.length, Number(places.value));
      publish();
    });
    join.addEventListener('click', () => command('join', { nick: mp.myNick }));
    ready.addEventListener('click', () => command('ready', { ready: !mine()?.ready }));
    leave.addEventListener('click', () => command('leave'));
    start.addEventListener('click', () => {
      if (!mp.isHost || !allReady()) return;
      race.stage = 'racing';
      race.startAt = Date.now() + 6200;
      publish();
    });
    cancel.addEventListener('click', () => {
      if (!mp.isHost || race?.stage !== 'waiting') return;
      const raceId = race.id;
      race = null;
      send('cancel', { raceId });
      render();
    });

    function open() {
      render();
      if (mp.connected && !mp.isHost) {
        syncRequest = Date.now();
        send('query', { sent: syncRequest });
      }
    }

    function receive(packet, fromHost) {
      if (!mp.connected || !packet.id || packet.id === mp.myId) return;
      const action = packet.action;
      if (mp.isHost) {
        if (action === 'query') {
          send('sync', { to: packet.id, echo: packet.sent, clock: Date.now(), race });
        } else {
          hostCommand(action, packet.id, packet);
        }
        return;
      }
      if (!fromHost) return;
      if (action === 'cancel' && race?.id === packet.raceId) {
        race = null;
        render();
        return;
      }
      if (action === 'sync' && packet.to === mp.myId && packet.echo === syncRequest) {
        const roundTrip = Date.now() - packet.echo;
        if (Number.isFinite(packet.clock) && roundTrip >= 0 && roundTrip < bestLag) {
          bestLag = roundTrip;
          clockOffset = packet.clock - (packet.echo + roundTrip * 0.5);
        }
      } else if (action !== 'state') return;
      const next = packet.race;
      if (!next || !Array.isArray(next.racers) || next.racers.length > 8) return;
      if (race?.id === next.id && race.rev >= next.rev) return;
      race = next;
      render();
      acceptCurrentRace();
    }

    function removePlayer(id) {
      if (mp.isHost && race) hostCommand('leave', id, { raceId: race.id });
    }
    function maintain(time) {
      if (!mp.isHost || race?.stage !== 'racing' || time < nextMaintenance) return;
      nextMaintenance = time + 1000;
      if (Date.now() < race.startAt + 165000) return;
      for (const racer of race.racers) if (!racer.result) racer.result = { dnf: true };
      publish();
    }
    function finish(id, result) {
      if (race?.id !== id) return;
      command(result ? 'result' : 'leave', result ?? {});
    }
    function reset() {
      const previous = localRace;
      race = localRace = null;
      clockOffset = 0;
      bestLag = Infinity;
      syncRequest = null;
      if (previous) abort(previous);
      render();
    }
    return { open, now, receive, finish, reset, removePlayer, maintain };
  };
})();
