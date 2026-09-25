# GNU make reads this file before Makefile. It includes the frozen Makefile unchanged, so every
# target there behaves exactly as before, and adds the one target that is presentation only.
# The Makefile is part of the freeze fingerprint (pipeline/freeze.py); a new target written into it
# would move the digest, and validate.py would refuse to publish until the checks ran again.

include Makefile

.PHONY: hero

# The opening map and its timeline (IMF PortWatch weekly cargo per port, BPS quarterly growth) and
# the home-page card. Reads frozen inputs, never writes them; decides nothing. Research VM only.
hero:
	$(PY)/presentation/hero.py
