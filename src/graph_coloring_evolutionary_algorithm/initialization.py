import numpy as np#graph coloring problem by an evolutionary approach

#initialization
def init_population(n_ch:int,n_vertices:int,n_colors:int) -> list[np.ndarray] :
    ini_popu=[]
    for i in range(n_ch):
        ch=np.random.randint(1,n_colors+1,size=n_vertices)
        ini_popu.append(ch)
    return ini_popu

