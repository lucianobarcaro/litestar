import zipfile
import os
import argparse

argparser = argparse.ArgumentParser()
argparser.add_argument('outdir', default='.')
args, unknown = argparser.parse_known_args()

outfile = f'{args.outdir}/sistema.pkg'

print(f'Gerando o arquivo {outfile}')

with zipfile.PyZipFile(outfile,'w', compression=zipfile.ZIP_DEFLATED,
) as f:
    print('  Base')
    f.writepy('.')
    for curdir, subdirs, arquivos in os.walk('.'):
        if '__init__.py' in arquivos:
            print(f'    {curdir}')
            f.writepy(curdir)
