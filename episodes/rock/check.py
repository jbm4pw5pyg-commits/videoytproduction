from film import *
def sheet(name,short,ts,cols=4,size=.33):
    c=Film(short,size)
    sheet=Image.new('RGB',(cols*c.w,((len(ts)+cols-1)//cols)*c.h))
    for j,t in enumerate(ts):
        c.movie(t)
        sheet.paste(c.still(),((j%cols)*c.w,(j//cols)*c.h))
    sheet.save(name+'.jpg',quality=91)
main=[.49,2.9,3.65,5.6,7.63,8.6,10.5,15,16.9,19.5,23.9,25.2,26.8,29.3,31.61,33.8,36.1,39.45,41,46.6,50.4,53.5,56.7,58.4,60.2,64.9,66.94,70.9,74.55,75.99,78.5,80,82.5,83.8,85.9,89.3,90.68,93.43,94.2,97.38,99.8,104.76,107.82,109.3,114,118.3,120.8,122.97]
shorts=[.5,2.95,4.16,5.6,7.82,10.97,13.3,15.9,20.83,21.6,23,24.93,27.94,30.16,32.35,34.67,36.28,38.95,40.5,42]
if __name__=='__main__':
    sheet('view',0,main,4,.28)
    sheet('vs',1,shorts,5,.31)
