import binascii
import unicodedata


class QRCode:
    @staticmethod
    def pix(
        chave: str,
        favorecido: str,
        cidade: str,
        valor: int|float=0,
        cod_transf:str='',
        **extra
    ) -> str:
        def gen(_id, conteudo):
            # Aceita somente ASCII: remove acentos (é -> e, ç -> c, ã -> a ...)
            # e descarta o que não tiver correspondente ASCII
            conteudo = (
                unicodedata.normalize('NFKD', conteudo)
                .encode('ascii', 'ignore')
                .decode('ascii')
            )
            return f'{_id:02}{len(conteudo):02}{conteudo}'
        data = []
        # Payload Format Indicator
        data.append(gen(0, '01'))
        # Merchant Account Information
        data.append(
            gen(26,
                # Gui
                gen(0, 'BR.GOV.BCB.PIX') +
                # Chave
                gen(1, chave)
            )
        )
        # Merchant Category Code
        data.append(gen(52, extra.get('merchantCategoryCode', '0000')))
        # Tipo de moeda
        data.append(gen(53, '986'))
        # Valor
        if valor:
            data.append(gen(54, str(valor)))
        # País
        data.append(gen(58, 'BR'))
        # Favorecido
        data.append(gen(59, favorecido[:30]))
        data.append(gen(60, cidade[:30]))
        data.append(
            gen(
                62,
                gen(5, cod_transf or '***')
            )
        )
        data.append('6304')
        retorno = ''.join(data)
        crc = binascii.crc_hqx(retorno.encode('utf8'), 0xFFFF)
        return retorno + f'{crc:04X}'


def test_qrpix():
    q = ('00020126360014BR.GOV.BCB.PIX0114+55409876543215204000053039865406123.455802BR5908Eu Mesmo6008Cascavel62130509ValeNight6304ACE3')
    g = QRCode.pix(
        chave='+5540987654321',
        favorecido='Eu Mesmo',
        cidade='Cascavel',
        valor=123.45,
        cod_transf='ValeNight'
    )
    # print(f'{q=}\n{g=}\n{q==g}')
    assert q == g
