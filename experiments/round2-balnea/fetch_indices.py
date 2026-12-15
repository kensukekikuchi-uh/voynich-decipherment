"""Digitized manuscript. Only fetch from Universitat de València's public image service for this manuscript."""
from fetch import *
def source(folio,page,width,key):
 seed='https://weblioteca.uv.es/cgi-bin/iipsrv.fcgi?FIF=/bdigital/europeana/servicio/ms/0838/'
 path=f'uv_ms_0838_{page:04}_f{folio}.jp2&WID={width}&CVT=jpeg'
 return key+'.jpg',seed+path,'https://weblioteca.uv.es/cgi/view.pl?source=uv_ms_0838&div='+str(page)
run([source('1r',5,1900,'Index1r'),source('1v',6,1700,'Index1v'),source('12r',27,700,'UV12r'),source('2v',8,1000,'UV2v'),source('21v',46,1000,'UV21v')],'indices')
