import numpy as np
n_vertices=int(input("enter the number of vertices"))
n_edges=int(input("enter the number of edges"))
for i in range(n_edges):
    u,v=input("enter two vertices of an edge").split()
    u=int(u)
    v=int(v)
M_G=np.zeros((n_vertices,n_vertices))
M_G[u][v]=1
M_G[v][u]=1
print(type(M_G))
