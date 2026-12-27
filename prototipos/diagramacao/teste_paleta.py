"""Toda cor escolhida precisa gerar texto legível. Rode: python3 -m unittest teste_paleta"""
import itertools, unittest
from gerar import contraste, criar_paleta


class Paleta(unittest.TestCase):
    def test_contraste_em_qualquer_cor(self):
        for r, g, b in itertools.product(range(0, 256, 51), repeat=3):
            cor = f'#{r:02X}{g:02X}{b:02X}'
            with self.subTest(cor=cor):
                p = criar_paleta(cor)
                self.assertGreaterEqual(contraste(p['principal'], '#FFFFFF'), 7)
                self.assertGreaterEqual(contraste(p['secundaria'], '#FFFFFF'), 4.5)
                self.assertGreaterEqual(contraste(p['viva'], '#000000'), 9)
                self.assertGreaterEqual(contraste(p['viva'], p['principal']), 4.5)
                for fundo in ('claro', 'claro-viva'): self.assertGreaterEqual(contraste(p[fundo], '#000000'), 7)

    def test_formato_invalido(self):
        for cor in ('azul', '#123', '#GGGGGG'):
            with self.assertRaises(ValueError): criar_paleta(cor)


if __name__ == '__main__': unittest.main()
