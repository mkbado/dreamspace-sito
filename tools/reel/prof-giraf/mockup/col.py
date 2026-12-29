import numpy as np,cv2
X=np.arange(256)/255.
K=[(0,(0,0,0)),(.10,(40,4,0)),(.24,(150,24,2)),(.42,(236,84,8)),(.62,(255,160,34)),(.82,(255,226,120)),(1,(255,250,226))]
L=np.stack([np.interp(X,[k[0] for k in K],[k[1][c] for k in K]) for c in range(3)],-1).astype(np.uint8)
