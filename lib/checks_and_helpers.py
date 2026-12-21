#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Thu Jul  9 11:34:14 2026

@authors: Francesco Piscitelli
"""
###############################################################################
import importlib.metadata
import sys, time

###############################################################################

MIN_PYTHON_VERSION = (3, 10, 12)  

def checkPythonVersion():
    if sys.version_info < MIN_PYTHON_VERSION:
        print('\n \033[1;31mPython version too old, use at least Python 3.10.12! \033[1;37m\n')
        print(' ---> Exiting ... \n')
        print('------------------------------------------------------------- \n')
        time.sleep(2)
        sys.exit()

###############################################################################
# Checks for installed packages
###############################################################################
def _getMissingPackages(required):
    missing = set()
    for package in required:
        try:
            importlib.metadata.version(package)
        except importlib.metadata.PackageNotFoundError:
            missing.add(package)
    return missing


def checkPackagePcap():

    required = {'python-pcapng'}
    missing = _getMissingPackages(required)

    if missing:
        print('\n \033[1;31mpython-pcapng package missing, install with command: pip install python-pcapng\033[1;37m\n')
        print(' ---> Exiting ... \n')
        print('------------------------------------------------------------- \n')
        time.sleep(2)
        sys.exit()

    return True


def checkPackageKafka():

    required = {'flatbuffers', 'configargparse', 'confluent-kafka'}
    missing = _getMissingPackages(required)

    if missing:
        for pkg in missing:
            print('\n \033[1;31m{} package missing, install with command: pip install {}\033[1;37m\n'.format(pkg, pkg))
        print(' \033[1;31mor if you are not using kafka streaming mode, switch off mode')
        print(' ---> Exiting ... \n')
        print('------------------------------------------------------------- \n')
        time.sleep(2)
        sys.exit()

    return True

###############################################################################
 # Time stats helper          
###############################################################################
class timing():
    def __init__(self):
        self.start_time = time.time()
        self.last_lap   = time.time()

    def restart(self):
        self.start_time = time.time()
        self.last_lap   = time.time()
        
    def lap(self):       
           elapsed_time  = time.time() - self.last_lap
           self.last_lap = time.time()
           print('\n lap time: %.2f s' % elapsed_time)
           
    def stop(self):       
           stop_time = time.time() - self.start_time
           print('\nAnalysis completed in %.2f s' % stop_time)
           
        
        
        
        
        
        
        
        
        
        
        