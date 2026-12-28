import sys

PRIORITY_MIN = 0 #اقل قيمة مسموحة في الالولوية 
PRIORITY_MAX = 20# اكبر قيمة مسموحة للاولوية كما هو مطلوب في ملف المشروع 
AGING_THRESHOLD = 10# اذا عملية قعدت اكثر من ١٠ وحدات سيتم انقاص اولويتها 
HIGH_QUANTUM = 3
MEDIUM_QUANTUM = 4
# هنا يتم تقسيم طوابير الاولوية زي مثلا من ٠ الى ٦ اولوية عالية وهكذا 
HIGH_MAX_PRIORITY = 6
MEDIUM_MAX_PRIORITY = 13


def safe_int(s):# تحويل السترينج الى رقم بتطريقة امنة مع 
    s = s.strip()
    if not s:
        raise ValueError("Empty int")# للتعامل مع الخظا ومعرفها ما هو 
    return int(s)

def parse_pair_list(text):# لكي نستخرج الازواج المكتوبة بصيغة [x,y]
    t = text.strip()# حذف الفراغات من اليمين واليسار 
    pairs = []# empyt list to calcaulate the results
    i = 0
    while True:
        lb = t.find('[', i)# نبحث عن اول قوس داخل النص
        if lb == -1:# اذا لايوجد قوس سوف نخرج من الحلقة 
            break
        rb = t.find(']', lb + 1)# نبحث عن تسكيرة القوس الاخر 
        if rb == -1:# اذا ما لقينا معناها النص ناقص نتوقف
            break
        inner = t[lb + 1:rb].strip()# slice 
        #توخذ فقط ما داخل الاقواس 
        if '[' in inner or ']' in inner:# اذا لقينا اخرى قوسين داخل الاقواس الخارجية ندخل المؤشر اخرى 
            i = lb + 1
            continue
        if ',' in inner:# في فاصلة داخل الاقواس 
            a, b = inner.split(',', 1)# نقسم الجزء مرة واحدة من عند الفاصلة 
            a = a.strip()# اول رقم 
            b = b.strip()# ثاني رقم 
            # مثلا اذا كان سالب يحوله الى موجب ويتاكد من انه رقم كذلك المتغير الثاني نفس الاشي
            if a and b and (a.lstrip('-').isdigit()) and (b.lstrip('-').isdigit()):
                pairs.append((int(a), int(b)))# نضيف الارقام على ال الائحة
        i = rb + 1
    return pairs

def parse_cpu_inner(inner_text):# لاخذ محتوى ال cpu {}
    tokens = []
    buf = ""
    bracket_level = 0# لتتبع انه احنا داخل الاقواس 
    items = []
    for ch in inner_text:
        if ch == '[':
            bracket_level += 1# اذا احنا على القوس مباشرة لنزيد ال index لكي نصل الى النص الفعلي
        elif ch == ']':
            bracket_level = max(0, bracket_level - 1)# نصل الى النص قبل القوص الاخير لاننا نريد العمل من هناك 
       # تقسيم النص عندالفاصلة الخارجية 
        if ch == ',' and bracket_level == 0:
            if buf.strip():
                items.append(buf.strip())
            buf = ""
        else:
            buf += ch
    if buf.strip():
        items.append(buf.strip())

    for item in items:
        it = item.replace(" ", "")
        if not it:
            continue
            # اذا كان العنصر تاع الطلب R
        if it.startswith("R[") and it.endswith("]"):
            inside = it[2:-1]
            if ',' not in inside:
                raise ValueError(f"Bad request token: {item}")# اذا فش فاصلة بين الرقمين معناها في مشكلة 
            a, b = inside.split(',', 1)# قسمنا الرقمين بين الفاصلة مرة واحدة
            tokens.append(("REQ", int(a), int(b)))# تقسيم الى رقم التعريفي تاع العملية + عدد النسخ منها 
            continue
        if it.startswith("F[") and it.endswith("]"):# اذا كان الامر مش طلب ولكن تحرير نفس مبدأال طلب
            inside = it[2:-1]
            if ',' not in inside:
                raise ValueError(f"Bad release token: {item}")
            a, b = inside.split(',', 1)
            tokens.append(("REL", int(a), int(b)))
            continue
        if it.lstrip('-').isdigit():# اذا كان ليس تحرير ولا طلب وبرضو اذا كان رقم سالب عادي يتم تحويله هنا يعتبر وقت التنفيذ
            tokens.append(("TIME", int(it)))
            continue
        raise ValueError(f"Unrecognized CPU item: {item}")
    return tokens

def parse_sequence(seq_text):# هنا لتفكيك والتفريق بين عمليات ال cpu and i/o 
    s = seq_text.strip()
    bursts = []
    i = 0
    def skip_spaces(j):#  عشان تجاوز الفراغات التي بين ال cpu and i/o
        while j < len(s) and s[j].isspace():
            j += 1
        return j# هان منرجع قيمة المؤشر بعد ما تجاوزنا الفراغات 

    while i < len(s):
        i = skip_spaces(i)# قمية المؤشر بعد ما تجاوزنا الفراغات 
        if i >= len(s):# يمكن بعد ما خلصنا تجاوز الفراغات نخلص النص نفسه ف مشان هيك منطلع 
            break
        if s.startswith("CPU", i):
            j = s.find('{', i)
            if j == -1:
                raise ValueError("CPU missing '{'")# سوينا ايسبكشن هان لانه كي لا يرمي الخطأ ويخرج وانما فقط طباعة رسالة 
            k = s.find('}', j + 1)
            if k == -1:
                raise ValueError("CPU missing '}'")
            inner = s[j + 1:k].strip()# اخذنا النص داخل الاقواس فقط 
            tokens = parse_cpu_inner(inner)# نحول النص الى التنسيق المفهوم يحتوي على رقم العملية + كم نسخة منها 
            bursts.append(("CPU", CpuBurst(tokens)))
            i = k + 1
            continue
            #نفس فكرة فوق 
        if s.startswith("IO", i) or s.startswith("I/O", i):
            if s.startswith("I/O", i):
                i2 = i + 3
            else:
                i2 = i + 2
            j = s.find('{', i2)
            if j == -1:
                raise ValueError("IO missing '{'")
            k = s.find('}', j + 1)
            if k == -1:
                raise ValueError("IO missing '}'")
            inner = s[j + 1:k].strip()
            if not inner:
                raise ValueError("IO duration missing")
            dur = safe_int(inner)
            bursts.append(("IO", dur))
            i = k + 1
            continue
        i += 1

    if not bursts:
        raise ValueError("Empty sequence")
    if bursts[0][0] != "CPU" or bursts[-1][0] != "CPU":# هان كما هو طالب يعني لازم العمليات تبلش في cpu مش i\o
        raise ValueError("Sequence must start and end with CPU burst")
    return bursts

def parse_process_line(line):# تقرأ هذه الدالة السطر كامل بالعتماد على الدوال التي بالاعلى 
    raw = line.strip()# نشيل المسافات هان 
    if not raw or raw.startswith('#'):# تجاهل السطر الفاضي او في تعليق 
        return None

    init_resources = []# نخزن فيها الموارد الابتدائية 
    # حالة يعني قليلة الحدوث ولكن للاحتياط
    res_start = raw.find('[[')
    if res_start != -1:
        res_end = raw.find(']]', res_start + 2)# تجاوز قوسين الادخال 
        if res_end == -1:
            raise ValueError("Bad initial resources: missing ']]'")# اذا مش موجودات معناها في مشكلة وبلاش يعلق البرنامج منحط اكسبشن
        res_block = raw[res_start:res_end + 2]
        init_resources = parse_pair_list(res_block)
        prefix = raw[:res_start].strip()
        rest = raw[res_end + 2:].strip()
        # في حال  الحالة الطبيعية وهي عدم وجود اقواس 
    else:
        prefix = raw# نوخذ السطر كله 
        rest = ""# عشان نعبيه بعدين 

    pref = prefix.replace(',', ' ')# احتياط اذا في فواصل بين القيم نحولها الى مسافات
    # اول اشي منقسم النص عند كل مسافة 
    parts = [p for p in pref.split() if p.strip()]
    if len(parts) < 3:
        raise ValueError(f"Bad process header: {line}")
    pid = safe_int(parts[0])
    arrival = safe_int(parts[1])
    pr = safe_int(parts[2])

    if res_start == -1:
        cpu_pos = raw.find("CPU")
        if cpu_pos == -1:
            raise ValueError("No CPU burst found for process line")
        rest = raw[cpu_pos:].strip()

    seq = parse_sequence(rest)
    return Process(pid, arrival, pr, init_resources, seq)


class CpuBurst:
    def __init__(self, tokens):
        self.tokens = tokens[:]
        self.idx = 0
        self.time_left = 0
        self._advance_to_time_if_needed()

    def is_done(self):
        return self.idx >= len(self.tokens) and self.time_left == 0

    def _advance_to_time_if_needed(self):
        while self.time_left == 0 and self.idx < len(self.tokens):
            t = self.tokens[self.idx]
            if t[0] == "TIME":
                self.time_left = t[1]
                self.idx += 1
                break
            else:
                break

    def next_action_if_any(self):
        if self.idx < len(self.tokens):
            t = self.tokens[self.idx]
            if t[0] in ("REQ", "REL"):
                self.idx += 1
                return t
        return None

    def tick_cpu(self):
        if self.time_left > 0:
            self.time_left -= 1
        if self.time_left == 0:
            self._advance_to_time_if_needed()

class Process:
    def __init__(self, pid, arrival, priority, init_resources, sequence):
        self.pid = pid
        self.arrival = arrival
        self.priority = priority
        self.sequence = sequence
        self.seq_idx = 0
        self.state = "NEW"
        self.allocated = {}
        self.pending_request = None
        self.waiting_time_total = 0
        self.ready_wait_counter = 0
        self.turnaround = None
        self.finish_time = None
        self.cpu_executed = 0
        self.quantum_left = 0
        self.queue_level = None

    def current_burst_type(self):
        return self.sequence[self.seq_idx][0]

    def current_cpu_burst(self):
        return self.sequence[self.seq_idx][1]

    def current_io_duration(self):
        return self.sequence[self.seq_idx][1]

    def advance_burst(self):
        self.seq_idx += 1

    def is_finished(self):
        return self.seq_idx >= len(self.sequence)

    def clamp_priority(self):
        if self.priority < PRIORITY_MIN:
            self.priority = PRIORITY_MIN
        if self.priority > PRIORITY_MAX:
            self.priority = PRIORITY_MAX

class ResourceManager:
    def __init__(self, system_pairs):
        self.total = {}
        self.available = {}
        for rid, inst in system_pairs:
            self.total[rid] = inst
            self.available[rid] = inst

    def can_allocate(self, rid, count):
        return self.available.get(rid, 0) >= count

    def allocate(self, proc, rid, count):
        if count <= 0:
            return True
        if not self.can_allocate(rid, count):
            return False
        self.available[rid] -= count
        proc.allocated[rid] = proc.allocated.get(rid, 0) + count
        return True

    def release(self, proc, rid, count):
        if count <= 0:
            return
        held = proc.allocated.get(rid, 0)
        real = count if count <= held else held
        if real <= 0:
            return
        proc.allocated[rid] = held - real
        if proc.allocated[rid] == 0:
            del proc.allocated[rid]
        self.available[rid] = self.available.get(rid, 0) + real

    def release_all(self, proc):
        for rid in list(proc.allocated.keys()):
            self.release(proc, rid, proc.allocated[rid])


def queue_level_from_priority(p):
    if p <= HIGH_MAX_PRIORITY:
        return "HIGH"
    if p <= MEDIUM_MAX_PRIORITY:
        return "MEDIUM"
    return "LOW"

def quantum_for_level(level):
    if level == "HIGH":
        return HIGH_QUANTUM
    if level == "MEDIUM":
        return MEDIUM_QUANTUM
    return 10**9

class Simulator:
    def __init__(self, processes, resource_manager):
        self.processes = {p.pid: p for p in processes}
        self.rm = resource_manager
        self.time = 0
        self.running = None
        self.ready_high = []
        self.ready_med = []
        self.ready_low = []
        self.io_list = []
        self.waiting = []
        self.gantt = []
        self.deadlock_events = []

    def all_terminated(self):
        for p in self.processes.values():
            if p.state != "TERMINATED":
                return False
        return True

    def enqueue_ready(self, pid):
        p = self.processes[pid]
        p.state = "READY"
        p.queue_level = queue_level_from_priority(p.priority)
        p.ready_wait_counter = 0
        if p.queue_level == "HIGH":
            self.ready_high.append(pid)
        elif p.queue_level == "MEDIUM":
            self.ready_med.append(pid)
        else:
            self.ready_low.append(pid)

    def pop_next_ready(self):
    
        if self.ready_high:
           
            best_idx = 0
            best_priority = self.processes[self.ready_high[0]].priority
            for i, pid in enumerate(self.ready_high):
                if self.processes[pid].priority < best_priority:
                    best_priority = self.processes[pid].priority
                    best_idx = i
            return self.ready_high.pop(best_idx)
        if self.ready_med:
            best_idx = 0
            best_priority = self.processes[self.ready_med[0]].priority
            for i, pid in enumerate(self.ready_med):
                if self.processes[pid].priority < best_priority:
                    best_priority = self.processes[pid].priority
                    best_idx = i
            return self.ready_med.pop(best_idx)
        if self.ready_low:
            best_idx = 0
            best_priority = self.processes[self.ready_low[0]].priority
            for i, pid in enumerate(self.ready_low):
                if self.processes[pid].priority < best_priority:
                    best_priority = self.processes[pid].priority
                    best_idx = i
            return self.ready_low.pop(best_idx)
        return None

    def has_higher_ready_than(self, level):
        if level == "LOW":
            return bool(self.ready_high or self.ready_med)
        if level == "MEDIUM":
            return bool(self.ready_high)
        return False
    
    def has_higher_priority_ready(self, current_priority):
        """Check if any ready process has higher priority (lower number) than current"""
        for pid in self.ready_high:
            if self.processes[pid].priority < current_priority:
                return True
        for pid in self.ready_med:
            if self.processes[pid].priority < current_priority:
                return True
        for pid in self.ready_low:
            if self.processes[pid].priority < current_priority:
                return True
        return False

    def start_running(self, pid):
        p = self.processes[pid]
        p.state = "RUNNING"
        p.queue_level = queue_level_from_priority(p.priority)
        p.quantum_left = quantum_for_level(p.queue_level)
        self.running = pid

    def preempt_running(self):
        if self.running is None:
            return
        pid = self.running
        self.running = None
        self.enqueue_ready(pid)

    def add_gantt_tick(self, who):
        if not self.gantt:
            self.gantt.append([self.time, self.time + 1, who])
            return
        last = self.gantt[-1]
        if last[2] == who and last[1] == self.time:
            last[1] += 1
        else:
            self.gantt.append([self.time, self.time + 1, who])

    def _allocate_initial_resources(self, p):
        init_list = getattr(p, "_init_resources", [])
        for rid, cnt in init_list:
            if not self.rm.allocate(p, rid, cnt):
                raise ValueError(f"Initial resources cannot be allocated for PID {p.pid}")

    def tick_arrivals(self):
        for p in self.processes.values():
            if p.state == "NEW" and p.arrival == self.time:
                self._allocate_initial_resources(p)
                self.enqueue_ready(p.pid)

    def tick_io(self):
        new_io = []
        for pid, rem in self.io_list:
            if rem <= 0:  
                self.enqueue_ready(pid)
            else:
                new_io.append((pid, rem - 1)) 
        self.io_list = new_io

    def tick_waiting_for_resources(self):
        still_waiting = []
        for pid in self.waiting:
            p = self.processes[pid]
            req = p.pending_request
            if not req:
                continue
            _, rid, cnt = req
            if self.rm.allocate(p, rid, cnt):
                p.pending_request = None
                self.enqueue_ready(pid)
            else:
                still_waiting.append(pid)
        self.waiting = still_waiting

    def tick_aging(self):
        def age_queue(q):
            moved = []
            keep = []
            for pid in q:
                p = self.processes[pid]
                p.ready_wait_counter += 1
                if p.ready_wait_counter >= AGING_THRESHOLD:
                    p.ready_wait_counter = 0
                    p.priority -= 1
                    p.clamp_priority()
                    moved.append(pid)
                else:
                    keep.append(pid)
            return keep, moved

        self.ready_high, moved_h = age_queue(self.ready_high)
        self.ready_med, moved_m = age_queue(self.ready_med)
        self.ready_low, moved_l = age_queue(self.ready_low)

        for pid in (moved_h + moved_m + moved_l):
            self.enqueue_ready(pid)

    def tick_waiting_time_stats(self):
        for p in self.processes.values():
            if p.state in ("READY", "WAITING"):
                p.waiting_time_total += 1

    def detect_deadlock(self):
        waiting_pids = [pid for pid, p in self.processes.items()
                        if p.state == "WAITING" and p.pending_request]
        
        if not waiting_pids:
            return []
        
        active_pids = []
        for pid, p in self.processes.items():
            if p.state in ("READY", "RUNNING", "IO"):
                active_pids.append(pid)
        
        rids = sorted(self.rm.total.keys())
        rid_to_idx = {rid: i for i, rid in enumerate(rids)}
        m = len(rids)
        
        work = [self.rm.available.get(rid, 0) for rid in rids]
        
        for pid in active_pids:
            p = self.processes[pid]
            for rid, cnt in p.allocated.items():
                if rid in rid_to_idx:
                    work[rid_to_idx[rid]] += cnt
        
        allocation = {}
        request = {}
        for pid in waiting_pids:
            p = self.processes[pid]
            alloc_vec = [0] * m
            for rid, cnt in p.allocated.items():
                if rid in rid_to_idx:
                    alloc_vec[rid_to_idx[rid]] = cnt
            allocation[pid] = alloc_vec
            
            req_vec = [0] * m
            if p.pending_request:
                _, rid, cnt = p.pending_request
                if rid in rid_to_idx:
                    req_vec[rid_to_idx[rid]] = cnt
            request[pid] = req_vec
        
        finish = {pid: (sum(allocation[pid]) == 0) for pid in waiting_pids}
        
        changed = True
        while changed:
            changed = False
            for pid in waiting_pids:
                if finish[pid]:
                    continue
                req_vec = request[pid]
                can_finish = True
                for i in range(m):
                    if req_vec[i] > work[i]:
                        can_finish = False
                        break
                if can_finish:
                    alloc_vec = allocation[pid]
                    for i in range(m):
                        work[i] += alloc_vec[i]
                    finish[pid] = True
                    changed = True
        
        deadlocked = [pid for pid in waiting_pids if not finish[pid]]
        return deadlocked

    def recover_from_deadlock(self, deadlocked_pids):
        victims = []
        while True:
            dset = self.detect_deadlock()
            if not dset:
                break
            victim = self.choose_victim(dset)
            victims.append(victim)
            self.terminate_process(victim, reason="DEADLOCK_RECOVERY")
        return victims

    def choose_victim(self, deadlocked_pids):
        best = None
        for pid in deadlocked_pids:
            p = self.processes[pid]
            alloc_sum = sum(p.allocated.values())
            if best is None:
                best = pid
            else:
                bp = self.processes[best]
                b_alloc = sum(bp.allocated.values())
                if p.priority > bp.priority:
                    best = pid
                elif p.priority == bp.priority:
                    if alloc_sum > b_alloc:
                        best = pid
                    elif alloc_sum == b_alloc:
                        if p.cpu_executed < bp.cpu_executed:
                            best = pid
                        elif p.cpu_executed == bp.cpu_executed:
                            if p.pid < bp.pid:
                                best = pid
        return best

    def terminate_process(self, pid, reason="TERMINATED"):
        p = self.processes[pid]
        if self.running == pid:
            self.running = None
        self.ready_high = [x for x in self.ready_high if x != pid]
        self.ready_med = [x for x in self.ready_med if x != pid]
        self.ready_low = [x for x in self.ready_low if x != pid]
        self.io_list = [(x, rem) for (x, rem) in self.io_list if x != pid]
        self.waiting = [x for x in self.waiting if x != pid]
        self.rm.release_all(p)
        p.state = "TERMINATED"
        # Process finishes at the END of current time unit, so finish = time + 1
        p.finish_time = self.time + 1
        p.turnaround = p.finish_time - p.arrival

    def try_dispatch(self):
        if self.running is None:
            pid = self.pop_next_ready()
            if pid is not None:
                self.start_running(pid)
            return
        rp = self.processes[self.running]
   
        if self.has_higher_ready_than(rp.queue_level) or self.has_higher_priority_ready(rp.priority):
            self.preempt_running()
            pid = self.pop_next_ready()
            if pid is not None:
                self.start_running(pid)

    def tick_running_one_unit(self):
        if self.running is None:
            self.add_gantt_tick("IDLE")
            return

        pid = self.running
        p = self.processes[pid]
        
        cpu_burst = p.current_cpu_burst()
        
        
        if cpu_burst.time_left <= 0:
            action = cpu_burst.next_action_if_any()
            while action is not None:
                if action[0] == "REQ":
                    _, rid, cnt = action
                    if self.rm.allocate(p, rid, cnt):
                        pass
                    else:
                        p.state = "WAITING"
                        p.pending_request = ("REQ", rid, cnt)
                        self.waiting.append(pid)
                        self.running = None
                        self.add_gantt_tick("IDLE")
                        return
                elif action[0] == "REL":
                    _, rid, cnt = action
                    self.rm.release(p, rid, cnt)
                action = cpu_burst.next_action_if_any()

            cpu_burst._advance_to_time_if_needed()

          
            if cpu_burst.time_left <= 0 and cpu_burst.is_done():
                p.advance_burst()
                if p.is_finished():
                    self.terminate_process(pid, reason="NORMAL_TERMINATION")
                    return
                if p.current_burst_type() == "IO":
                    dur = p.current_io_duration()
                    p.advance_burst()
                    p.state = "IO"
                    self.io_list.append((pid, dur))
                    self.running = None
                    return
                return

        self.add_gantt_tick(pid)
        cpu_burst.tick_cpu()
        p.cpu_executed += 1
        p.quantum_left -= 1


        if cpu_burst.time_left <= 0 and cpu_burst.is_done():
            p.advance_burst()
            if p.is_finished():
                self.terminate_process(pid, reason="NORMAL_TERMINATION")
                return
            if p.current_burst_type() == "IO":
                dur = p.current_io_duration()
                p.advance_burst()
                p.state = "IO"
                self.io_list.append((pid, dur))
                self.running = None
                return

        if self.running == pid:
            if p.queue_level in ("HIGH", "MEDIUM") and p.quantum_left <= 0:
                self.preempt_running()

    def step(self):
        self.tick_arrivals()
        self.tick_io()
        self.tick_waiting_for_resources()
        self.tick_aging()
        self.try_dispatch()
        self.tick_waiting_time_stats()
        self.tick_running_one_unit()

        deadlocked = self.detect_deadlock()
        if deadlocked:
            victims = self.recover_from_deadlock(deadlocked)
            self.deadlock_events.append({
                "time": self.time,
                "deadlocked": deadlocked[:],
                "victims": victims[:]
            })

        self.time += 1

    def run(self):
        for p in self.processes.values():
            p.state = "NEW"
        while not self.all_terminated():
            self.step()

    def print_results(self):
        print("\n==================== GANTT CHART ====================")
        
        if self.gantt:
            top_line = "┌"
            mid_line = "│"
            bot_line = "└"
            
            for i, seg in enumerate(self.gantt):
                start, end, who = seg[0], seg[1], seg[2]
                duration = end - start
                width = max(duration * 2, 4)
                
                if who == "IDLE":
                    label = "IDLE"
                else:
                    label = f"P{who}"
                
                padding = width - len(label)
                left_pad = padding // 2
                right_pad = padding - left_pad
                
                top_line += "─" * width
                mid_line += " " * left_pad + label + " " * right_pad
                bot_line += "─" * width
                
                if i < len(self.gantt) - 1:
                    top_line += "┬"
                    mid_line += "│"
                    bot_line += "┴"
            
            top_line += "┐"
            mid_line += "│"
            bot_line += "┘"
            
            print(top_line)
            print(mid_line)
            print(bot_line)
            
            # Time markers
            time_line = ""
            current_pos = 0
            for i, seg in enumerate(self.gantt):
                start, end, who = seg[0], seg[1], seg[2]
                duration = end - start
                width = max(duration * 2, 4)
                
                if i == 0:
                    time_line += str(start)
                    current_pos = len(str(start))
                
                spaces_needed = width + 1 - current_pos
                if spaces_needed > 0:
                    time_line += " " * spaces_needed
                time_line += str(end)
                current_pos = len(str(end))
            
            print(time_line)
        
        print("\nSimple format:")
        for seg in self.gantt:
            start, end, who = seg[0], seg[1], seg[2]
            label = f"P{who}" if who != "IDLE" else "IDLE"
            print(f"  {start:>3} -> {end:>3} : {label}")

        # Stats
        total_wait = 0
        total_turn = 0
        n = 0
        for p in sorted(self.processes.values(), key=lambda x: x.pid):
            if p.state == "TERMINATED":
                n += 1
                total_wait += p.waiting_time_total
                total_turn += p.turnaround if p.turnaround is not None else 0

        avg_wait = (total_wait / n) if n else 0.0
        avg_turn = (total_turn / n) if n else 0.0

        print("\n==================== SUMMARY ====================")
        print(f"Total time: {self.time}")
        print(f"Average Waiting Time: {avg_wait:.3f}")
        print(f"Average Turnaround Time: {avg_turn:.3f}")

        print("\n==================== PROCESS DETAILS ====================")
        for p in sorted(self.processes.values(), key=lambda x: x.pid):
            print(f"PID={p.pid} | arrival={p.arrival} | finish={p.finish_time} | "
                  f"waiting={p.waiting_time_total} | turnaround={p.turnaround} | "
                  f"cpu_executed={p.cpu_executed}")

        print("\n==================== DEADLOCK REPORT ====================")
        if not self.deadlock_events:
            print("No deadlock detected.")
        else:
            for e in self.deadlock_events:
                print(f"Time {e['time']}: Deadlock among {e['deadlocked']} -> Terminated {e['victims']}")


def load_input_file(filename):
    try:
        with open(filename, 'r') as f:
            lines = f.readlines()
    except FileNotFoundError:
        print(f"Error: file not found: {filename}")
        sys.exit(1)

    cleaned = []
    for line in lines:
        t = line.strip()
        if not t or t.startswith('#'):
            continue
        cleaned.append(line.rstrip('\n'))

    if not cleaned:
        raise ValueError("Empty input file")

    system_line = cleaned[0]
    system_pairs = parse_pair_list(system_line)
    if not system_pairs:
        raise ValueError("System resources line is invalid")

    rm = ResourceManager(system_pairs)

    processes = []
    for line in cleaned[1:]:
        p = parse_process_line(line)
        if p is None:
            continue
        p._init_resources = getattr(p, "_init_resources", [])
        rs = line.find('[[')
        if rs != -1:
            re = line.find(']]', rs + 2)
            if re != -1:
                init_block = line[rs:re + 2]
                p._init_resources = parse_pair_list(init_block)
        processes.append(p)

    return rm, processes


def main():
    if len(sys.argv) >= 2:
        filename = sys.argv[1]
    else:
        filename = input("Enter input filename: ").strip()

    rm, processes = load_input_file(filename)
    sim = Simulator(processes, rm)
    sim.run()
    sim.print_results()


if __name__ == "__main__":
    main()