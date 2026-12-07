def heat_exchanger_step(t1_start, t1_end, t1_step):
    q_steps = int((t1_end-t1_start)/t1_step) + 1
    for i in range(q_steps):
        t1 = t1_start + i*t1_step
        t2 = t1 - 10
        if t2>60:
            print("Включен дополнительный контур")
        print(t1,t2)
heat_exchanger_step(20,100,10)
