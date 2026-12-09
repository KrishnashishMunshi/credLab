# Plain-HTTP login lab

One file, no dependencies (`app.py`, Python 3.8+). Serves a login form over **unencrypted HTTP** so you can practise sniffing credentials with tcpdump.

**Demo login:** `student` / `lab-pass-123`. Only use fake credentials, and only on machines and networks you own or are authorised to test.

## Run it

```bash
sudo python3 app.py          # port 80, which is what tcpdump's "port http" matches
# or, without root:
PORT=8080 python3 app.py     # then sniff "port 8080" instead of "port http"
```

Open `http://localhost/` and log in. The form POSTs `username=...&password=...` in cleartext. The server never logs request bodies.

## The sniffing command

Run it in a second terminal **before** you log in. Keep it on a single line.

```bash
# Linux (-i any also covers loopback)
sudo tcpdump -i any -l -A port http or port ftp or port smtp or port imap or port pop3 or port telnet | egrep -i -B5 'pass=|pwd=|log=|login=|user=|username=|pw=|passw=|passwd=|password=|pass:|user:|username:|password:|login:|pass |user '

# macOS: swap -i any for -i lo0 (localhost) or -i en0 (Wi-Fi)
```

Expected output (the credentials are in the POST body):

```
Content-Type: application/x-www-form-urlencoded

username=student&password=lab-pass-123
```

Tested on Ubuntu 24.04, capturing a `curl` POST to this server.

### Things that can go wrong

- **No `-i` flag:** tcpdump defaults to the first interface (eth0/en0), which never sees localhost traffic. Use `-i lo` (Linux) or `-i lo0` (macOS) for localhost, or `-i any` on Linux.
- **Pasted over several lines:** a line break inside the quoted egrep pattern turns it into two patterns, and the first ends in `|`, which is an empty alternative. That matches *every* line, so you get all the traffic. Tested: 2 of 2 lines matched with the break and 0 of 2 without it.
- **Options after the filter (`... port telnet -l -A`):** works with GNU/Linux tcpdump, but BSD/macOS treats `-l -A` as part of the filter and errors out. Put options first.
- **Wrong port:** `port http` means port 80 only. If you run on 8080, use `port 8080`.
- **HTTPS hides it:** with TLS the same capture shows only encrypted bytes. Running the lab over HTTP and then HTTPS makes a good comparison.

## Why not Vercel?

Vercel [serves every deployment over HTTPS and redirects HTTP with a 308](https://vercel.com/docs/encryption). Its docs say this "can't be disabled". Your browser would hit port 80 once, get redirected, and send the login over TLS, so tcpdump would show nothing readable.

## Free ways to serve plain HTTP

1. **Run it locally (best for a class demo).** `sudo python3 app.py`, sniff with `-i lo`. It needs no hosting, account or internet.
2. **Two machines on one LAN or hotspot.** Run the server on a laptop, log in from a phone or second VM, and sniff on the server machine. This is closer to a real network attack. Sniffing a third machine's traffic only works on a hub, Wi-Fi in monitor mode, or with a mirrored port.
3. **Free cloud VM.** Oracle Cloud and Google Cloud list an Always Free VM ([comparison](https://github.com/cloudcommunity/Cloud-Free-Tier-Comparison)). Open port 80 in the firewall and run `sudo python3 app.py`. VMs serve plain HTTP unless you add TLS. Sniff on your own machine (the client), where your outgoing POST is visible. Check signup requirements, such as a card for verification, on the provider's page.