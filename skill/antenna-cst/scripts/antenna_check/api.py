import cst.interface as ci
print([m for m in dir(ci.DesignEnvironment) if not m.startswith('_')])
print('---module---')
print([m for m in dir(ci) if not m.startswith('_')])
