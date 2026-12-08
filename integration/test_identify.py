"""Small synthetic headers for the two public format identification paths."""
import struct,tempfile,unittest,zlib
from pathlib import Path
from identify import identify

class Identification(unittest.TestCase):
    def setUp(self):
        d=tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.root=Path(d.name)

    def test_osmium(self):
        p=self.root/"sample.dosm"
        h=struct.pack("<8s12Q32s",b"DUDZOS2\n",141,1,1,2,32,1,0,0,0,0,1,142,bytes(32))
        data=h+struct.pack("<I",zlib.crc32(h))+b"xx"
        p.write_bytes(data)
        self.assertIn("Osmium",identify(p))
        for bad in (data[:-1],b"X"+data[1:],data[:136]+bytes(4)+data[140:]):
            p.write_bytes(bad)
            with self.assertRaises(ValueError):identify(p)

    def test_kestrel(self):
        p=self.root/"sample.kz"
        h=struct.pack("<4sIQQQ1sIQIQ",b"GGUF",3,1,0,1,b"x",1,1,0,0).ljust(64,b"\0")
        data=h+struct.pack("<8sQ4Q2I",b"DUDZKZ22",1,0,4,120,4,0,0)+bytes(36)
        p.write_bytes(data)
        self.assertIn("KZ22",identify(p))
        for bad in (data[:-1],h+bytes(96),data.replace(b"DUDZKZ22",b"DUDZKZ21")):
            p.write_bytes(bad)
            with self.assertRaises(ValueError):identify(p)

if __name__=="__main__":
    unittest.main()
