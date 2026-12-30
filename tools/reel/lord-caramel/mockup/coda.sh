cd /tmp/cl; for i in 1 2 4 5; do python3 scatti2.py $i 1080 1350 56; done
python3 giorno.py 900 1000 24
python3 ripresa2.py arco 1080 1920 50 81
python3 ripresa2.py arco 720 1280 14 $(python3 -c "print(','.join(str(i) for i in list(range(0,42,2))+list(range(42,81))))")
echo FATTO
