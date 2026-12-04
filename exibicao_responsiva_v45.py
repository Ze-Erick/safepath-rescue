import pygame


COR_BARRA = (8, 11, 15)


class ExibicaoResponsiva:
    """
    Mantem uma superficie logica com tamanho fixo e
    apresenta o conteudo proporcionalmente na janela real.

    Recursos:
    - tela cheia;
    - janela redimensionavel;
    - alternancia por F11 e Alt+Enter;
    - escala proporcional sem deformacao;
    - barras de compensacao;
    - conversao do mouse real para coordenadas logicas.
    """

    def __init__(
        self,
        largura_logica,
        altura_logica,
        titulo,
        iniciar_tela_cheia=True,
        tamanho_janela=None,
        cor_barra=COR_BARRA,
    ):
        self.largura_logica = int(
            largura_logica
        )

        self.altura_logica = int(
            altura_logica
        )

        self.titulo = titulo
        self.cor_barra = cor_barra

        self.tela_cheia = bool(
            iniciar_tela_cheia
        )

        if tamanho_janela is None:
            tamanho_janela = (
                self.largura_logica,
                self.altura_logica,
            )

        self.tamanho_janela = tuple(
            tamanho_janela
        )

        self.superficie = pygame.Surface(
            (
                self.largura_logica,
                self.altura_logica,
            )
        )

        self.janela = None

        self.escala = 1.0
        self.deslocamento_x = 0
        self.deslocamento_y = 0

        self.largura_renderizada = (
            self.largura_logica
        )

        self.altura_renderizada = (
            self.altura_logica
        )

        pygame.display.set_caption(
            self.titulo
        )

        self._criar_janela()

    def _obter_tamanho_tela(self):
        tamanhos = (
            pygame.display
            .get_desktop_sizes()
        )

        if tamanhos:
            return tamanhos[0]

        informacao = pygame.display.Info()

        return (
            informacao.current_w,
            informacao.current_h,
        )

    def _criar_janela(self):
        if self.tela_cheia:
            tamanho = (
                self._obter_tamanho_tela()
            )

            self.janela = (
                pygame.display.set_mode(
                    tamanho,
                    pygame.FULLSCREEN,
                )
            )

        else:
            self.janela = (
                pygame.display.set_mode(
                    self.tamanho_janela,
                    pygame.RESIZABLE,
                )
            )

        pygame.display.set_caption(
            self.titulo
        )

        self._recalcular_apresentacao()

    def _recalcular_apresentacao(self):
        largura_real = max(
            1,
            self.janela.get_width(),
        )

        altura_real = max(
            1,
            self.janela.get_height(),
        )

        escala_x = (
            largura_real
            / self.largura_logica
        )

        escala_y = (
            altura_real
            / self.altura_logica
        )

        self.escala = min(
            escala_x,
            escala_y,
        )

        self.largura_renderizada = max(
            1,
            int(
                self.largura_logica
                * self.escala
            ),
        )

        self.altura_renderizada = max(
            1,
            int(
                self.altura_logica
                * self.escala
            ),
        )

        self.deslocamento_x = (
            largura_real
            - self.largura_renderizada
        ) // 2

        self.deslocamento_y = (
            altura_real
            - self.altura_renderizada
        ) // 2

    def processar_evento(self, evento):
        """
        Retorna True quando o evento foi tratado
        pelo sistema de exibicao.
        """

        if evento.type == pygame.VIDEORESIZE:
            if not self.tela_cheia:
                largura = max(
                    800,
                    evento.w,
                )

                altura = max(
                    600,
                    evento.h,
                )

                self.tamanho_janela = (
                    largura,
                    altura,
                )

                self.janela = (
                    pygame.display.set_mode(
                        self.tamanho_janela,
                        pygame.RESIZABLE,
                    )
                )

                self._recalcular_apresentacao()

            return True

        if evento.type == pygame.KEYDOWN:
            if evento.key == pygame.K_F11:
                self.alternar_tela_cheia()
                return True

            if (
                evento.key == pygame.K_RETURN
                and evento.mod & pygame.KMOD_ALT
            ):
                self.alternar_tela_cheia()
                return True

        return False

    def alternar_tela_cheia(self):
        self.tela_cheia = (
            not self.tela_cheia
        )

        self._criar_janela()

    def apresentar(self):
        """
        Escala e apresenta a superficie logica
        na janela real, sem deformacao.
        """

        self._recalcular_apresentacao()

        self.janela.fill(
            self.cor_barra
        )

        if (
            self.largura_renderizada
            == self.largura_logica
            and self.altura_renderizada
            == self.altura_logica
        ):
            quadro = self.superficie

        else:
            quadro = (
                pygame.transform.smoothscale(
                    self.superficie,
                    (
                        self.largura_renderizada,
                        self.altura_renderizada,
                    ),
                )
            )

        self.janela.blit(
            quadro,
            (
                self.deslocamento_x,
                self.deslocamento_y,
            ),
        )

        pygame.display.flip()

    def converter_mouse(
        self,
        posicao_real=None,
    ):
        """
        Converte a posicao do mouse da janela
        real para a superficie logica.

        Retorna None quando o cursor estiver
        sobre uma barra de compensacao.
        """

        if posicao_real is None:
            posicao_real = (
                pygame.mouse.get_pos()
            )

        mouse_x, mouse_y = posicao_real

        relativo_x = (
            mouse_x
            - self.deslocamento_x
        )

        relativo_y = (
            mouse_y
            - self.deslocamento_y
        )

        if (
            relativo_x < 0
            or relativo_y < 0
            or relativo_x
            >= self.largura_renderizada
            or relativo_y
            >= self.altura_renderizada
        ):
            return None

        logico_x = int(
            relativo_x
            / self.escala
        )

        logico_y = int(
            relativo_y
            / self.escala
        )

        logico_x = max(
            0,
            min(
                self.largura_logica - 1,
                logico_x,
            ),
        )

        logico_y = max(
            0,
            min(
                self.altura_logica - 1,
                logico_y,
            ),
        )

        return (
            logico_x,
            logico_y,
        )

    def obter_diagnostico(self):
        return {
            "logica": (
                self.largura_logica,
                self.altura_logica,
            ),
            "janela": (
                self.janela.get_width(),
                self.janela.get_height(),
            ),
            "escala": round(
                self.escala,
                4,
            ),
            "deslocamento": (
                self.deslocamento_x,
                self.deslocamento_y,
            ),
            "renderizada": (
                self.largura_renderizada,
                self.altura_renderizada,
            ),
            "tela_cheia": (
                self.tela_cheia
            ),
        }
