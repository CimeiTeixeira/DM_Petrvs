"""
.. topic:: dim_fat (views)

    Este é o módulo das dimensões e fatos do DM.

.. topic:: Ações relacionadas ao módulo

    * Tela inicial: index
    * Carregar tabelas de stage: carregaStage


"""

# dim_fat/views.py

from flask import render_template, flash, Blueprint
from sqlalchemy import cast, Date
from sqlalchemy.sql import label
from sqlalchemy.orm import aliased
from project import db, app
from project.models import di_cadeia_valor, di_objetivos, di_planejamentos, di_processos, ft_objetivos, ft_processos, st_cadeia_valor, st_objetivos, st_planejamentos, st_processos, st_processos_entregas,\
                           st_unidades, st_usuarios, st_planos_entregas, st_planos_trabalho,\
                           st_entregas, st_avaliacoes, st_trabalhos,st_objetivos_entregas,\
                           di_tempo, di_unidades, di_usuarios, di_planos_entregas, di_planos_trabalho,\
                           di_avaliacoes, di_trabalhos, di_entregas, ft_planejamento, ft_desempenho, ft_cadeia_valor

import os
from datetime import datetime as dt, date, timedelta
import time

import logging
from threading import Thread

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
LOGGER = logging.getLogger(__name__)

dim_fat = Blueprint("dim_fat",__name__)


################################
# Função para popular a di_tempo
###############################

def populando_di_tempo(data_ini: date, data_fim: date):
    """
    Preenche a tabela di_tempo com as datas de um intervalo específico.
    """

    # Limpa tabela di_tempo
    db.session.query(di_tempo).delete()
    db.session.commit()
    LOGGER.info(f'...')
    LOGGER.info(f'Início da carga de dimensões. Banco: {os.environ.get("PETRVS_DB_DATABASE")}.')
    LOGGER.info(f'Dimensão di_tempo esvaziada.')

    # Loop para preencher a tabela di_tempo
    data_inserir = data_ini
    while data_inserir <= data_fim:
        
        # Principais dados do dia
        ano             = data_inserir.year
        mes             = data_inserir.month
        dia             = data_inserir.day
        quinzena        = (data_inserir.month - 1) // 3 + 1
        semana          = data_inserir.isocalendar()[1]
        dia_semana      = data_inserir.strftime('%A')
        mes_nome        = data_inserir.strftime('%B')

        # Determina se o dia esta num final de semana
        final_de_semana = data_inserir.weekday() >= 5  # Sábado (5) or Domingo (6)

        # Determina o bimestre

        if mes in [1, 2]:
            bimestre = 1
        elif mes in [3, 4]:
            bimestre = 2
        elif mes in [5, 6]:
            bimestre = 3
        elif mes in [7, 8]:
            bimestre = 4
        elif mes in [9, 10]:
            bimestre = 5
        else:
            bimestre = 6
        
        nome_bimestre = f'{bimestre}º Bimestre/{ano}'

        # Determina o trimestre

        if mes in [1, 2, 3]:
            trimestre = 1
        elif mes in [4, 5, 6]:
            trimestre = 2
        elif mes in [7, 8, 9]:
            trimestre = 3
        else:
            trimestre = 4

        nome_trimestre = f'{trimestre}º Trimestre/{ano}'

        # Determina o quadrimestre
        if mes in [1, 2, 3, 4]:
            quadrimestre = 1
        elif mes in [5, 6, 7, 8]:
            quadrimestre = 2
        else:
            quadrimestre = 3

        nome_quadrimestre = f'{quadrimestre}º Quadrimestre/{ano}'

        # Determina o semestre

        if mes in [1, 2, 3, 4, 5, 6]:
            semestre = 1
        else:
            semestre = 2

        nome_semestre = f'{semestre}º Semestre/{ano}'

        # Verifica se é feriado - falta implementar

        feriado = False

        # Cria o objeto di_tempo
        registra_tempo = di_tempo(db_data           = data_inserir,
                                    ano               = ano,
                                    mes               = mes,
                                    dia               = dia,
                                    quinzena          = quinzena,
                                    semana            = semana,
                                    dia_semana        = dia_semana,
                                    mes_nome          = mes_nome,
                                    final_de_semana   = final_de_semana,
                                    feriado           = feriado,
                                    bimestre          = bimestre,
                                    nome_bimestre     = nome_bimestre,  
                                    trimestre         = trimestre,
                                    nome_trimestre    = nome_trimestre,
                                    quadrimestre      = quadrimestre,
                                    nome_quadrimestre = nome_quadrimestre,
                                    semestre          = semestre,
                                    nome_semestre     = nome_semestre)  
        
        db.session.add(registra_tempo)
        data_inserir += timedelta(days=1)
    
    db.session.commit()
    LOGGER.info(f'Dimensão di_tempo preenchida.')


################################
# função que executa cargas das dimensões
###############################

def carga_dimensoes():
    """ 
    Preenche as tabelas de dimensão.
    """
    
    # Criando a di_unidades

        # Limpa tabela di_unidades
    db.session.query(di_unidades).delete()
    db.session.commit()
    LOGGER.info(f'Dimensão di_unidades esvaziada.')

        # Lê os dados da st_unidades     
    ler_st_unidades = st_unidades.query.all()
    LOGGER.info(f'Stage st_unidades com {len(ler_st_unidades)} registros.')

        # Popula a di_unidades  
    for unidade in ler_st_unidades:

        if unidade.data_inativacao == None:
            data_inativacao = None
        else:
            # data_inativacao = dt.strptime(unidade.data_inativacao,'%Y-%m-%d 00:00:00.000')
            data_inativacao = unidade.data_inativacao

        nova_unidade = di_unidades(id              = unidade.id,
                                   sigla           = unidade.sigla,
                                   nome            = unidade.nome,
                                   unidade_pai_id  = unidade.unidade_pai_id,
                                   uf              = unidade.uf,
                                   path            = unidade.path,
                                   codigo          = unidade.codigo,
                                   data_inativacao = data_inativacao)
        
        db.session.add(nova_unidade)

    db.session.commit()
    LOGGER.info(f'Dimensão di_unidades preenchida.')

    # Criando a di_usuarios

        # Limpa tabela di_usuarios
    db.session.query(di_usuarios).delete()
    db.session.commit()
    LOGGER.info(f'Dimensão di_usuarios esvaziada.')

        # Lê os dados da st_usuarios
    ler_st_usuarios = st_usuarios.query.all()
    LOGGER.info(f'Stage st_usuarios com {len(ler_st_usuarios)} registros.')
    
        # Popula a di_usuarios
    for usuario in ler_st_usuarios:
        novo_usuario = di_usuarios(id                       = usuario.id,
                                   nome                     = usuario.nome,
                                   email                    = usuario.email,
                                   cpf                      = usuario.cpf,
                                   matricula                = usuario.matricula,
                                   data_nascimento          = usuario.data_nascimento,
                                   uf                       = usuario.uf,
                                   sexo                     = usuario.sexo,
                                   situacao_funcional       = usuario.situacao_funcional,
                                   data_modificacao         = usuario.data_modificacao,
                                   modalidade_pgd           = usuario.modalidade_pgd,
                                   participa_pgd            = usuario.participa_pgd,
                                   nome_jornada             = usuario.nome_jornada,
                                   cod_jornada              = usuario.cod_jornada)
        
        db.session.add(novo_usuario)
    db.session.commit()    
    LOGGER.info(f'Dimensão di_usuarios preenchida.')

    # Criando a di_planos_entregas

        # Limpa tabela di_planos_entregas
    db.session.query(di_planos_entregas).delete()
    db.session.commit()
    LOGGER.info(f'Dimensão di_planos_entregas esvaziada.')

        # Lê os dados da st_planos_entregas
    ler_st_planos_entregas = st_planos_entregas.query.all()
    LOGGER.info(f'Stage st_planos_entregas com {len(ler_st_planos_entregas)} registros.')

        # Popula a di_planos_entregas
    for plano_entrega in ler_st_planos_entregas:
        novo_plano_entrega = di_planos_entregas(id                = plano_entrega.id,
                                                numero            = plano_entrega.numero,
                                                data_inicio       = plano_entrega.data_inicio,
                                                data_fim          = plano_entrega.data_fim,
                                                data_arquivamento = plano_entrega.data_arquivamento,
                                                nome              = plano_entrega.nome,
                                                status            = plano_entrega.status,
                                                planejamento_id   = plano_entrega.planejamento_id,
                                                cadeia_valor_id   = plano_entrega.cadeia_valor_id,
                                                unidade_id        = plano_entrega.unidade_id,
                                                programa_id       = plano_entrega.programa_id,
                                                avaliacao_id      = plano_entrega.avaliacao_id,
                                                okr_id            = plano_entrega.okr_id)
        
        db.session.add(novo_plano_entrega)
    db.session.commit()
    LOGGER.info(f'Dimensão di_planos_entregas preenchida.')

    # Criando a di_planos_trabalho

        # Limpa tabela di_planos_trabalho
    db.session.query(di_planos_trabalho).delete()
    db.session.commit()
    LOGGER.info(f'Dimensão di_planos_trabalho esvaziada.')

        # Lê os dados da st_planos_trabalho
    ler_st_planos_trabalho = st_planos_trabalho.query.all()
    LOGGER.info(f'Stage st_planos_trabalho com {len(ler_st_planos_trabalho)} registros.')

        # Popula a di_planos_trabalho
    for plano_trabalho in ler_st_planos_trabalho:
        novo_plano_trabalho = di_planos_trabalho(id                           = plano_trabalho.id,
                                                 carga_horaria                = plano_trabalho.carga_horaria,
                                                 numero                       = plano_trabalho.numero,
                                                 data_inicio                  = plano_trabalho.data_inicio,
                                                 data_fim                     = plano_trabalho.data_fim,
                                                 forma_contagem_carga_horaria = plano_trabalho.forma_contagem_carga_horaria,
                                                 status                       = plano_trabalho.status)
        
        db.session.add(novo_plano_trabalho)
    db.session.commit()
    LOGGER.info(f'Dimensão di_planos_trabalho preenchida.')

    # Criando di_avaliacoes

        # Limpa tabela di_avaliacoes
    db.session.query(di_avaliacoes).delete()
    db.session.commit()
    LOGGER.info(f'Dimensão di_avaliacoes esvaziada.')

        # Lê os dados da st_avaliacoes
    ler_st_avaliacoes = st_avaliacoes.query.all()
    LOGGER.info(f'Stage st_avaliacoes com {len(ler_st_avaliacoes)} registros.')

        # Popula a di_avaliacoes
    for avaliacao in ler_st_avaliacoes:

        if avaliacao.data_recurso == None:
            data_recurso = None
        else:
            # data_recurso = dt.strptime(avaliacao.data_recurso,'%Y-%m-%d 00:00:00.000')  
            data_recurso = avaliacao.data_recurso  

        nova_avaliacao = di_avaliacoes(id                   = avaliacao.id,
                                        data_avaliacao      = avaliacao.data_avaliacao,
                                        nota                = avaliacao.nota,
                                        recurso             = avaliacao.recurso,
                                        data_recurso        = data_recurso,
                                        avaliador_nome      = avaliacao.avaliador_nome,
                                        tipo_avaliacao_nome = avaliacao.tipo_avaliacao_nome,
                                        tipo_avaliacao_tipo = avaliacao.tipo_avaliacao_tipo,
                                        tipo_avaliacao_nota_descricao  = avaliacao.tipo_avaliacao_nota_descricao,
                                        plano_entrega_id               = avaliacao.plano_entrega_id,
                                        plano_trabalho_consolidacao_id = avaliacao.plano_trabalho_consolidacao_id) 
        
        db.session.add(nova_avaliacao)
    db.session.commit()
    LOGGER.info(f'Dimensão di_avaliacoes preenchida.')

    # Criando di_trabalhos

        # Limpa tabela di_trabalhos
    db.session.query(di_trabalhos).delete()
    db.session.commit()
    LOGGER.info(f'Dimensão di_trabalhos esvaziada.')

        # Lê os dados da st_trabalhos
    ler_st_trabalhos = st_trabalhos.query.all()
    LOGGER.info(f'Stage st_trabalhos com {len(ler_st_trabalhos)} registros.')

        # Popula a di_trabalhos
    for trabalho in ler_st_trabalhos: 

        novo_trabalho = di_trabalhos(id                                  = trabalho.id,
                                     atividade_data_distribuicao         = trabalho.atividade_data_distribuicao,
                                     atividade_descricao                 = trabalho.atividade_descricao,
                                     atividade_status                    = trabalho.atividade_status,
                                     atividade_progresso                 = trabalho.atividade_progresso,
                                     prazo                               = trabalho.prazo,
                                     tempo_utilizado                     = trabalho.tempo_utilizado,
                                     tipo_atividade_nome                 = trabalho.tipo_atividade_nome,
                                     plano_trabalho_consolidacao_status  = trabalho.plano_trabalho_consolidacao_status,
                                     avaliacao_id                        = trabalho.avaliacao_id,
                                     entrega_id                          = trabalho.entrega_id,
                                     usuario_id                          = trabalho.usuario_id,
                                     unidade_id                          = trabalho.unidade_id,
                                     plano_trabalho_id                   = trabalho.plano_trabalho_id,
                                     forca_trabalho                      = trabalho.forca_trabalho) 
        
        db.session.add(novo_trabalho)
    db.session.commit()
    LOGGER.info(f'Dimensão di_trabalhos preenchida.')

    # Criando di_entregas

        # Limpa tabela di_entregas
    db.session.query(di_entregas).delete()
    db.session.commit()
    LOGGER.info(f'Dimensão di_entregas esvaziada.')

        # Lê os dados da st_entregas
    ler_st_entregas = st_entregas.query.all()
    LOGGER.info(f'Stage st_entregas com {len(ler_st_entregas)} registros.')

        # Popula a di_entregas
    for entrega in ler_st_entregas: 

        nova_entrega = di_entregas(id                  = entrega.id,
                                   homologado          = entrega.homologado,
                                   progresso_esperado  = entrega.progresso_esperado,
                                   progresso_realizado = entrega.progresso_realizado,
                                   data_inicio         = entrega.data_inicio,
                                   data_fim            = entrega.data_fim,
                                   descricao           = entrega.descricao,
                                   destinatario        = entrega.destinatario,
                                   meta_tipo           = entrega.meta_tipo,
                                   meta_valor          = entrega.meta_valor,
                                   realizado_tipo      = entrega.realizado_tipo,
                                   realizado_valor     = entrega.realizado_valor,
                                   descricao_meta      = entrega.descricao_meta,
                                   descricao_entrega   = entrega.descricao_entrega,
                                   plano_entrega_id    = entrega.plano_entrega_id,
                                   unidade_sigla       = entrega.unidade_sigla,
                                   unidade_nome        = entrega.unidade_nome,
                                   unidade_id          = entrega.unidade_id,
                                   grupo_nome          = entrega.grupo_nome,
                                   grupo_desc          = entrega.grupo_desc)
        
        db.session.add(nova_entrega)
    db.session.commit()
    LOGGER.info(f'Dimensão di_entregas preenchida.')

    # Criando a di_objetivos

        # Limpa tabela di_objetivos
    db.session.query(di_objetivos).delete()
    db.session.commit()
    LOGGER.info(f'Dimensão di_objetivos esvaziada.')

        # Lê os dados da st_planos_entregas
    ler_st_objetivos = st_objetivos.query.all()
    LOGGER.info(f'Stage st_objetivos com {len(ler_st_objetivos)} registros.')

        # Popula a di_objetivos
    for objetivo in ler_st_objetivos:
        novo_objetivo = di_objetivos(id                 = objetivo.id,
                                     planejamento_id    = objetivo.planejamento_id,
                                     sequencia          = objetivo.sequencia,
                                     fundamentacao      = objetivo.fundamentacao,
                                     nome               = objetivo.nome,
                                     eixo_tematico_nome = objetivo.eixo_tematico_nome,
                                     entrega_id         = objetivo.entrega_id,
                                     objetivo_pai_id    = objetivo.objetivo_pai_id,
                                     objetivo_superior_id = objetivo.objetivo_superior_id)
        
        db.session.add(novo_objetivo)
    db.session.commit()
    LOGGER.info(f'Dimensão di_objetivos preenchida.')

    # Criando a di_planejamentos

        # Limpa tabela di_planejamentos
    db.session.query(di_planejamentos).delete()
    db.session.commit()
    LOGGER.info(f'Dimensão di_planejamentos esvaziada.')

        # Lê os dados da st_planos_entregas
    ler_st_planejamentos = st_planejamentos.query.all()
    LOGGER.info(f'Stage st_planejamentos com {len(ler_st_planejamentos)} registros.')

        # Popula a di_planejamentos
    for planejamento in ler_st_planejamentos:
        novo_planejamento = di_planejamentos(id             = planejamento.id,
                                             nome           = planejamento.nome,
                                             missao         = planejamento.missao,
                                             visao          = planejamento.visao,
                                             data_inicio    = planejamento.data_inicio,
                                             data_fim       = planejamento.data_fim,
                                             valores        = planejamento.valores,
                                             entidade_nome  = planejamento.entidade_nome,
                                             entidade_sigla = planejamento.entidade_sigla)
        
        db.session.add(novo_planejamento)
    db.session.commit()
    LOGGER.info(f'Dimensão di_planejamentos preenchida.')    

    # Criando a di_processos

        # Limpa tabela di_processos
    db.session.query(di_processos).delete()
    db.session.commit()
    LOGGER.info(f'Dimensão di_processos esvaziada.')

        # Lê os dados da st_processos
    ler_st_processos = st_processos.query.all()
    LOGGER.info(f'Stage st_processos com {len(ler_st_processos)} registros.')

        # Popula a di_processos
    for processo in ler_st_processos:
        novo_processo = di_processos(id              = processo.id,
                                     nome            = processo.nome,
                                     sequencia       = processo.sequencia,
                                     cadeia_valor_id = processo.cadeia_valor_id,
                                     processo_pai_id = processo.processo_pai_id,
                                     entrega_id      = processo.entrega_id)
        
        db.session.add(novo_processo)
    db.session.commit()
    LOGGER.info(f'Dimensão di_processos preenchida.')  

    # Criando a di_cadeia_valor

        # Limpa tabela di_cadeia_valor
    db.session.query(di_cadeia_valor).delete()
    db.session.commit()
    LOGGER.info(f'Dimensão di_cadeia_valor esvaziada.')

        # Lê os dados da st_cadeia_valor
    ler_st_cadeia_valor = st_cadeia_valor.query.all()
    LOGGER.info(f'Stage st_cadeia_valor com {len(ler_st_cadeia_valor)} registros.')

        # Popula a di_cadeia_valor
    for cadeia in ler_st_cadeia_valor:
        nova_cadeia = di_cadeia_valor(id          = cadeia.id,
                                      nome        = cadeia.nome,
                                      entidade_id = cadeia.entidade_id,
                                      unidade_id  = cadeia.unidade_id,
                                      data_inicio = cadeia.data_inicio,
                                      data_fim    = cadeia.data_fim)
        
        db.session.add(nova_cadeia)
    db.session.commit()
    LOGGER.info(f'Dimensão di_cadeia_valor preenchida.')  

    
######################################
# Função para criar a ft_processos
###################################

def carga_ft_processos(*args):
    """ 
    Preenche a tabela fato ft_processos.
    """
    with app.app_context():
        
        start_time = time.perf_counter()

        # ft_processos com di_processos

        if 'di_processos' in args:
            LOGGER.info(f'Iniciando ligação da ft_processos com di_processos.')
            # Juntando referência a processos (pegando chaves substitutas)
            processo_proc = db.session.query(di_processos.di_processos_id) \
                                .all()
            LOGGER.info(f'  ft_processos com di_processos: {len(processo_proc)} registros.')

            # Limpa tabela ft_planejamento. Ela será recriada a partir da consulta acima
            db.session.query(ft_planejamento).delete()
            db.session.commit()

            for item in processo_proc:  
                if item.di_processos_id is None:
                    pr_sk = -1
                else:   
                    pr_sk = item.di_processos_id

                nova_ft_processos = ft_processos(di_processos_id = pr_sk,
                                                 di_cadeia_valor_id = -1,
                                                 di_entregas_id     = -1,
                                                 di_unidades_id     = -1)
            
                db.session.add(nova_ft_processos)  
            db.session.commit()
            LOGGER.info(f'  ft_processos conectada com com di_processos.')

        # ft_processos com di_cadeia_valor

        if 'di_cadeia_valor' in args:
            LOGGER.info(f'Iniciando ligação da ft_processos com di_cadeia_valor.')
            # Juntando referência a cadeia de valor (pegando chaves substitutas)
            processo_cadeia = db.session.query(di_cadeia_valor.di_cadeia_valor_id,
                                               ft_processos.di_entregas_id,
                                               ft_processos.di_unidades_id,
                                               ft_processos.di_processos_id) \
                                .join(di_processos, di_processos.di_processos_id == ft_processos.di_processos_id) \
                                .outerjoin(di_cadeia_valor, di_cadeia_valor.id == di_processos.cadeia_valor_id)\
                                .all()
            LOGGER.info(f'  ft_processos com di_cadeia_valor: {len(processo_cadeia)} registros.')

            # Limpa tabela ft_processos. Ela será recriada a partir da consulta acima
            db.session.query(ft_processos).delete()
            db.session.commit()

            for item in processo_cadeia:  
                if item.di_cadeia_valor_id is None:
                    cv_sk = -1
                else:   
                    cv_sk = item.di_cadeia_valor_id

                nova_ft_processos = ft_processos(di_processos_id    = item.di_processos_id,
                                                 di_cadeia_valor_id = cv_sk,
                                                 di_entregas_id     = item.di_entregas_id,
                                                 di_unidades_id     = item.di_unidades_id)
            
                db.session.add(nova_ft_processos)  
            db.session.commit()
            LOGGER.info(f'  ft_processos conectada com com di_cadeia_valor.')

        # ft_processos com di_entregas

        if 'di_entregas' in args:
            LOGGER.info(f'Iniciando ligação da ft_processos com di_entregas.')
            # Juntando referência a entregas (pegando chaves substitutas)
            processo_ent = db.session.query(di_entregas.di_entregas_id,
                                            ft_processos.di_cadeia_valor_id,\
                                            ft_processos.di_unidades_id,
                                            ft_processos.di_processos_id) \
                                .join(di_processos, di_processos.di_processos_id == ft_processos.di_processos_id) \
                                .outerjoin(st_processos_entregas, st_processos_entregas.cadeia_processo_id == di_processos.id)\
                                .outerjoin(di_entregas, di_entregas.id == st_processos_entregas.entrega_id) \
                                .all()
            LOGGER.info(f'  ft_processos com di_entregas: {len(processo_ent)} registros.')

            # Limpa tabela ft_processos. Ela será recriada a partir da consulta acima
            db.session.query(ft_processos).delete()
            db.session.commit()

            for item in processo_ent:  
                if item.di_entregas_id is None:
                    en_sk = -1
                else:   
                    en_sk = item.di_entregas_id

                nova_ft_processos = ft_processos(di_processos_id    = item.di_processos_id,
                                                 di_cadeia_valor_id = item.di_cadeia_valor_id,
                                                 di_unidades_id     = item.di_unidades_id,
                                                 di_entregas_id     = en_sk)
            
                db.session.add(nova_ft_processos)  
            db.session.commit()
            LOGGER.info(f'  ft_processos conectada com com di_entregas.')

        # ft_processos com di_unidades relacionadas a entregas

        if 'di_unidades' in args:
            LOGGER.info(f'Iniciando ligação da ft_processos com di_unidades.')
            # Juntando referência a unidades (pegando chaves substitutas)
            processo_unid = db.session.query(di_unidades.di_unidades_id,
                                             ft_processos.di_cadeia_valor_id,\
                                             ft_processos.di_entregas_id,
                                             ft_processos.di_processos_id) \
                                .outerjoin(di_entregas, di_entregas.di_entregas_id == ft_processos.di_entregas_id) \
                                .outerjoin(di_unidades, di_unidades.id == di_entregas.unidade_id)\
                                .all()
            LOGGER.info(f'  ft_processos com di_unidades: {len(processo_unid)} registros.')

            # Limpa tabela ft_processos. Ela será recriada a partir da consulta acima
            db.session.query(ft_processos).delete()
            db.session.commit()

            for item in processo_unid:  
                if item.di_unidades_id is None:
                    un_sk = -1
                else:   
                    un_sk = item.di_unidades_id

                nova_ft_processos = ft_processos(di_processos_id    = item.di_processos_id,
                                                 di_cadeia_valor_id = item.di_cadeia_valor_id,
                                                 di_unidades_id     = un_sk,
                                                 di_entregas_id     = item.di_entregas_id)
            
                db.session.add(nova_ft_processos)  
            db.session.commit()
            LOGGER.info(f'  ft_processos conectada com com di_unidades.')

        end_time = time.perf_counter()
        
        elapsed_time = (end_time - start_time)/60
        LOGGER.info(f'Tempo total de carga da ft_processos: {elapsed_time:.2f} minutos.')
        LOGGER.info(f'...')            
    
######################################
# Função para criar a ft_objetivos
###################################

def carga_ft_objetivos(*args):
    """ 
    Preenche a tabela fato ft_objetivos.
    """
    with app.app_context():
        
        start_time = time.perf_counter()

        # ft_objetivos com di_objetivos

        if 'di_objetivos' in args:
            LOGGER.info(f'Iniciando ligação da ft_objetivos com di_objetivos.')
            # Juntando referência a processos (pegando chaves substitutas)
            objetivo_obj = db.session.query(di_objetivos.di_objetivos_id) \
                                .all()
            LOGGER.info(f'  ft_objetivos com di_objetivos: {len(objetivo_obj)} registros.')

            # Limpa tabela ft_objetivos. Ela será recriada a partir da consulta acima
            db.session.query(ft_objetivos).delete()
            db.session.commit()

            for item in objetivo_obj:  
                if item.di_objetivos_id is None:
                    ob_sk = -1
                else:   
                    ob_sk = item.di_objetivos_id

                nova_ft_objetivos = ft_objetivos(di_objetivos_id     = ob_sk,
                                                 di_planejamentos_id = -1,
                                                 di_unidades_id      = -1,
                                                 di_entregas_id      = -1)
            
                db.session.add(nova_ft_objetivos)  
            db.session.commit()
            LOGGER.info(f'  ft_objetivos conectada com com di_objetivos.')

        # ft_objetivos com di_planejamentos

        if 'di_planejamentos' in args:
            LOGGER.info(f'Iniciando ligação da ft_objetivos com di_planejamentos.')
            # Juntando referência a planejamentos (pegando chaves substitutas)
            objetivo_pla = db.session.query(di_planejamentos.di_planejamentos_id,
                                            ft_objetivos.di_objetivos_id,
                                            ft_objetivos.di_unidades_id,
                                            ft_objetivos.di_entregas_id) \
                                .join(di_objetivos, di_objetivos.di_objetivos_id == ft_objetivos.di_objetivos_id) \
                                .outerjoin(di_planejamentos, di_planejamentos.id == di_objetivos.planejamento_id)\
                                .all()
            LOGGER.info(f'  ft_objetivos com di_planejamentos: {len(objetivo_pla)} registros.')

            # Limpa tabela ft_objetivos. Ela será recriada a partir da consulta acima
            db.session.query(ft_objetivos).delete()
            db.session.commit()

            for item in objetivo_pla:  
                if item.di_planejamentos_id is None:
                    pl_sk = -1
                else:   
                    pl_sk = item.di_planejamentos_id

                nova_ft_objetivos = ft_objetivos(di_objetivos_id     = item.di_objetivos_id,
                                                 di_planejamentos_id = pl_sk,
                                                 di_unidades_id      = item.di_unidades_id,
                                                 di_entregas_id      = item.di_entregas_id)
            
                db.session.add(nova_ft_objetivos)  
            db.session.commit()
            LOGGER.info(f'  ft_objetivos conectada com com di_planejamentos.')

        # ft_objetivos com di_entregas

        if 'di_entregas' in args:
            LOGGER.info(f'Iniciando ligação da ft_objetivos com di_entregas.')
            # Juntando referência a entregas (pegando chaves substitutas)
            objetivo_ent = db.session.query(di_entregas.di_entregas_id,
                                            ft_objetivos.di_objetivos_id,
                                            ft_objetivos.di_unidades_id,
                                            ft_objetivos.di_planejamentos_id) \
                                .join(di_objetivos, di_objetivos.di_objetivos_id == ft_objetivos.di_objetivos_id) \
                                .outerjoin(st_objetivos_entregas, st_objetivos_entregas.planejamento_objetivo_id == di_objetivos.id)\
                                .outerjoin(di_entregas, di_entregas.id == st_objetivos_entregas.entrega_id) \
                                .all()
            LOGGER.info(f'  ft_objetivos com di_entregas: {len(objetivo_ent)} registros.')

            # Limpa tabela ft_objetivos. Ela será recriada a partir da consulta acima
            db.session.query(ft_objetivos).delete()
            db.session.commit()

            for item in objetivo_ent:  
                if item.di_entregas_id is None:
                    en_sk = -1
                else:   
                    en_sk = item.di_entregas_id

                nova_ft_objetivos = ft_objetivos(di_objetivos_id    = item.di_objetivos_id,
                                                 di_planejamentos_id = item.di_planejamentos_id,
                                                 di_unidades_id     = item.di_unidades_id,
                                                 di_entregas_id     = en_sk)
            
                db.session.add(nova_ft_objetivos)  
            db.session.commit()
            LOGGER.info(f'  ft_objetivos conectada com com di_entregas.')

        # ft_objetivos com di_unidades relacionadas a entregas

        if 'di_unidades' in args:
            LOGGER.info(f'Iniciando ligação da ft_objetivos com di_unidades.')
            # Juntando referência a unidades (pegando chaves substitutas)
            objetivo_unid = db.session.query(di_unidades.di_unidades_id,
                                             ft_objetivos.di_objetivos_id,\
                                             ft_objetivos.di_entregas_id,
                                             ft_objetivos.di_planejamentos_id) \
                                .outerjoin(di_entregas, di_entregas.di_entregas_id == ft_objetivos.di_entregas_id) \
                                .outerjoin(di_unidades, di_unidades.id == di_entregas.unidade_id)\
                                .all()
            LOGGER.info(f'  ft_objetivos com di_unidades: {len(objetivo_unid)} registros.')

            # Limpa tabela ft_objetivos. Ela será recriada a partir da consulta acima
            db.session.query(ft_objetivos).delete()
            db.session.commit()

            for item in objetivo_unid:  
                if item.di_unidades_id is None:
                    un_sk = -1
                else:   
                    un_sk = item.di_unidades_id

                nova_ft_objetivos = ft_objetivos(di_objetivos_id     = item.di_objetivos_id,
                                                 di_planejamentos_id = item.di_planejamentos_id,
                                                 di_unidades_id      = un_sk,
                                                 di_entregas_id      = item.di_entregas_id)
            
                db.session.add(nova_ft_objetivos)  
            db.session.commit()
            LOGGER.info(f'  ft_objetivos conectada com com di_unidades.')


        end_time = time.perf_counter()
        
        elapsed_time = (end_time - start_time)/60
        LOGGER.info(f'Tempo total de carga da ft_objetivos: {elapsed_time:.2f} minutos.')
        LOGGER.info(f'...')


######################################
# Função para criar a ft_cadeia_valor
###################################

def carga_ft_cadeia_valor(*args):
    """ 
    Preenche a tabela fato ft_cadeia_valor.
    """
    with app.app_context():
        
        start_time = time.perf_counter()

        if 'di_tempo' in args:

            # Limpa tabela ft_cadeia_valor
            db.session.query(ft_cadeia_valor).delete()
            db.session.commit()
            LOGGER.info(f'...')
            LOGGER.info(f'Início montagem da ft_cadeia_valor. Banco: {os.environ.get("PETRVS_DB_DATABASE")}.')
            LOGGER.info(f'Fato ft_cadeia_valor esvaziada.')

            LOGGER.info(f'Iniciando construção de ft_cadeia_valor, já conectanto com di_tempo.')

            # Montando ft_cadeia_valor a partir de st_cadeia_valor e juntando com di_tempo, usando data_inicio e data_fim como referência (pegando sk da dimensão)

            di_tempo_alias = aliased(di_tempo)

            ft_cadeia_valor_tempo = db.session.query(st_cadeia_valor.nome,
                                                     label('cadeia_valor_id', st_cadeia_valor.id),
                                                     label('di_tempo_ini_id', di_tempo.id),
                                                     label('di_tempo_fim_id', di_tempo_alias.id)) \
                                    .join(di_tempo, cast(st_cadeia_valor.data_inicio, Date) == cast(di_tempo.db_data, Date)) \
                                    .join(di_tempo_alias, cast(st_cadeia_valor.data_fim, Date) == cast(di_tempo_alias.db_data, Date)) \
                                    .all()
            
            LOGGER.info(f'  ft_cadeia_valor com di_tempo: {len(ft_cadeia_valor_tempo)} registros.')
            for item in ft_cadeia_valor_tempo:  # percorre os resultados do join e cria regisrtros na ft_cadeia_valor, um a um.
                ## Aqui ft_cadeia_valor é criada, pois recebe dados pela primeira vez
                nova_ft_cadeia_valor = ft_cadeia_valor(nome                  = item.nome,
                                                       cadeia_valor_id       = item.cadeia_valor_id,
                                                       di_tempo_ini_id       = item.di_tempo_ini_id,
                                                       di_tempo_fim_id       = item.di_tempo_fim_id,
                                                       di_processos_id       = -1,
                                                       di_planos_entregas_id = -1,
                                                       di_unidades_id        = -1)
                
                db.session.add(nova_ft_cadeia_valor)  
            db.session.commit()
            LOGGER.info(f'  ft_cadeia_valor criada e conectada com di_tempo.')


    # ft_cadeia_valor com di_unidades

        if 'di_unidades' in args:
            LOGGER.info(f'Iniciando ligação da ft_cadeia_valor com di_unidades.')
            # Juntando referência a unidades (pegando chaves substitutas)
            cadeia_valor_unidades = db.session.query(di_unidades.di_unidades_id,
                                                     ft_cadeia_valor.nome,
                                                     ft_cadeia_valor.cadeia_valor_id,
                                                     ft_cadeia_valor.di_tempo_ini_id,
                                                     ft_cadeia_valor.di_tempo_fim_id) \
                                .join(st_cadeia_valor, st_cadeia_valor.id == ft_cadeia_valor.cadeia_valor_id) \
                                .outerjoin(di_unidades, di_unidades.id == st_cadeia_valor.unidade_id) \
                                .all()
            LOGGER.info(f'  ft_cadeia_valor com di_unidades: {len(cadeia_valor_unidades)} registros.')

            # Limpa tabela ft_cadeia_valor. Ela será recriada a partir da consulta acima
            db.session.query(ft_cadeia_valor).delete()
            db.session.commit()

            for item in cadeia_valor_unidades:  
                if item.di_unidades_id is None:
                    un_sk = -1
                else:   
                    un_sk = item.di_unidades_id

                nova_ft_cadeia_valor = ft_cadeia_valor(nome                  = item.nome,
                                                       cadeia_valor_id       = item.cadeia_valor_id,
                                                       di_tempo_ini_id       = item.di_tempo_ini_id,
                                                       di_tempo_fim_id       = item.di_tempo_fim_id,
                                                       di_unidades_id        = un_sk,
                                                       di_planos_entregas_id = -1,
                                                       di_processos_id       = -1)
            
                db.session.add(nova_ft_cadeia_valor)  
            db.session.commit()
            LOGGER.info(f'  ft_cadeia_valor conectada com di_unidades.')
    
    # ft_cadeia_valor com di_planos_entregas

        if 'di_planos_entregas' in args:
            LOGGER.info(f'Iniciando ligação da ft_cadeia_valor com di_planos_entregas.')
            # Juntando referência a planos de entregas (pegando chaves substitutas)
            cadeia_valor_pe = db.session.query(di_planos_entregas.di_planos_entregas_id,
                                               ft_cadeia_valor.nome,
                                               ft_cadeia_valor.cadeia_valor_id,
                                               ft_cadeia_valor.di_tempo_ini_id,
                                               ft_cadeia_valor.di_tempo_fim_id,
                                               ft_cadeia_valor.di_unidades_id) \
                                .outerjoin(di_planos_entregas, di_planos_entregas.cadeia_valor_id == ft_cadeia_valor.cadeia_valor_id) \
                                .all()
            LOGGER.info(f'  ft_cadeia_valor com di_planos_entregas: {len(cadeia_valor_pe)} registros.')

            # Limpa tabela ft_cadeia_valor. Ela será recriada a partir da consulta acima
            db.session.query(ft_cadeia_valor).delete()
            db.session.commit()

            for item in cadeia_valor_pe:  
                if item.di_planos_entregas_id is None:
                    pe_sk = -1
                else:   
                    pe_sk = item.di_planos_entregas_id

                nova_ft_cadeia_valor = ft_cadeia_valor(nome                  = item.nome,
                                                       cadeia_valor_id       = item.cadeia_valor_id,
                                                       di_tempo_ini_id       = item.di_tempo_ini_id,
                                                       di_tempo_fim_id       = item.di_tempo_fim_id,
                                                       di_unidades_id        = item.di_unidades_id,
                                                       di_planos_entregas_id = pe_sk,
                                                       di_processos_id       = -1)
            
                db.session.add(nova_ft_cadeia_valor)  
            db.session.commit()
            LOGGER.info(f'  ft_cadeia_valor conectada com di_planos_entregas.')

    # ft_cadeia_valor com di_processos

        if 'di_processos' in args:
            LOGGER.info(f'Iniciando ligação da ft_cadeia_valor com di_processos.')
            # Juntando referência a processos (pegando chaves substitutas)
            cadeia_valor_proc = db.session.query(di_processos.di_processos_id,
                                                 ft_cadeia_valor.di_planos_entregas_id,
                                                 ft_cadeia_valor.nome,
                                                 ft_cadeia_valor.cadeia_valor_id,
                                                 ft_cadeia_valor.di_tempo_ini_id,
                                                 ft_cadeia_valor.di_tempo_fim_id,
                                                 ft_cadeia_valor.di_unidades_id) \
                                .outerjoin(di_processos, di_processos.cadeia_valor_id == ft_cadeia_valor.cadeia_valor_id) \
                                .all()
            LOGGER.info(f'  ft_cadeia_valor com di_processos: {len(cadeia_valor_proc)} registros.')

            # Limpa tabela ft_cadeia_valor. Ela será recriada a partir da consulta acima
            db.session.query(ft_cadeia_valor).delete()
            db.session.commit()

            for item in cadeia_valor_proc:  
                if item.di_processos_id is None:
                    pc_sk = -1
                else:   
                    pc_sk = item.di_processos_id

                nova_ft_cadeia_valor = ft_cadeia_valor(nome                  = item.nome,
                                                       cadeia_valor_id       = item.cadeia_valor_id,
                                                       di_tempo_ini_id       = item.di_tempo_ini_id,
                                                       di_tempo_fim_id       = item.di_tempo_fim_id,
                                                       di_planos_entregas_id = item.di_planos_entregas_id,
                                                       di_unidades_id        = item.di_unidades_id,
                                                       di_processos_id       = pc_sk)
            
                db.session.add(nova_ft_cadeia_valor)  
            db.session.commit()
            LOGGER.info(f'  ft_cadeia_valor conectada com di_processos.')    


        end_time = time.perf_counter()
        
        elapsed_time = (end_time - start_time)/60
        LOGGER.info(f'Tempo total de carga da ft_cadeia_valor: {elapsed_time:.2f} minutos.')
        LOGGER.info(f'...')



######################################
# Função para criar a ft_planejamento
###################################

def carga_ft_planejamento(*args):
    """ 
    Preenche a tabela fato ft_planejamento.
    """
    with app.app_context():
        
        start_time = time.perf_counter()

        if 'di_tempo' in args:

            # Limpa tabela ft_planejamento
            db.session.query(ft_planejamento).delete()
            db.session.commit()
            LOGGER.info(f'...')
            LOGGER.info(f'Início montagem da ft_planejamento. Banco: {os.environ.get("PETRVS_DB_DATABASE")}.')
            LOGGER.info(f'Fato ft_planejamento esvaziada.')

            LOGGER.info(f'Iniciando construção de ft_planejamento, já conectanto com di_tempo.')

    # Montando ft_planejamento a partir de di_planejamentos e juntando com di_tempo, usando data_inicio como referência (pegando sk da dimensão)
    
            ft_planejamento_tempo = db.session.query(di_planejamentos.id,
                                                     di_planejamentos.di_planejamentos_id,
                                                     label('di_tempo_ini_id', di_tempo.id)) \
                                    .join(di_tempo, cast(di_planejamentos.data_inicio, Date) == cast(di_tempo.db_data, Date)) \
                                    .all()
            
            LOGGER.info(f'  ft_planejamento com di_tempo: {len(ft_planejamento_tempo)} registros.')
            for item in ft_planejamento_tempo:  # percorre os resultados do join e cria regisrtros na ft_planejamento, um a um.
                ## Aqui ft_planejamento é criada, pois recebe dados pela primeira vez
                nova_ft_planejamento = ft_planejamento(di_planejamentos_id = item.di_planejamentos_id,
                                                       di_tempo_ini_id     = item.di_tempo_ini_id,
                                                       di_objetivos_id     = -1,
                                                       di_entregas_id      = -1)
                
                db.session.add(nova_ft_planejamento)  
            db.session.commit()
            LOGGER.info(f'  ft_planejamento criada e conectada com di_tempo.')

    # ft_planejamento com di_objetivos

        if 'di_objetivos' in args:
            LOGGER.info(f'Iniciando ligação da ft_planejamento com di_objetivos.')
            # Juntando referência a objetivos (pegando chaves substitutas)
            planejameto_obj = db.session.query(di_objetivos.di_objetivos_id,
                                               ft_planejamento.di_planejamentos_id,
                                               ft_planejamento.di_tempo_ini_id) \
                                .join(di_planejamentos, di_planejamentos.di_planejamentos_id == ft_planejamento.di_planejamentos_id)\
                                .outerjoin(di_objetivos, di_objetivos.planejamento_id == di_planejamentos.id) \
                                .all()
            LOGGER.info(f'  ft_planejamento com di_objetivos: {len(planejameto_obj)} registros.')

            # Limpa tabela ft_planejamento. Ela será recriada a partir da consulta acima
            db.session.query(ft_planejamento).delete()
            db.session.commit()

            for item in planejameto_obj:  
                if item.di_objetivos_id is None:
                    ob_sk = -1
                else:   
                    ob_sk = item.di_objetivos_id

                nova_ft_planejamento = ft_planejamento(di_planejamentos_id = item.di_planejamentos_id,
                                                       di_tempo_ini_id     = item.di_tempo_ini_id,
                                                       di_objetivos_id     = ob_sk,
                                                       di_entregas_id      = -1)
            
                db.session.add(nova_ft_planejamento)  
            db.session.commit()
            LOGGER.info(f'  ft_planejamento conectada com com di_objetivos.')

    # ft_planejamento com di_entregas

        if 'di_entregas' in args:
            LOGGER.info(f'Iniciando ligação da ft_planejamento com di_entregas.')
            # Juntando referência a objetivos (pegando chaves substitutas)
            planejameto_ent = db.session.query(di_entregas.di_entregas_id,
                                               ft_planejamento.di_objetivos_id,\
                                               ft_planejamento.di_planejamentos_id,
                                               ft_planejamento.di_tempo_ini_id) \
                                .join(di_objetivos, di_objetivos.di_objetivos_id == ft_planejamento.di_objetivos_id) \
                                .outerjoin(st_objetivos_entregas, st_objetivos_entregas.planejamento_objetivo_id == di_objetivos.id)\
                                .outerjoin(di_entregas, di_entregas.id == st_objetivos_entregas.entrega_id) \
                                .all()
            LOGGER.info(f'  ft_planejamento com di_entregas: {len(planejameto_ent)} registros.')

            # Limpa tabela ft_planejamento. Ela será recriada a partir da consulta acima
            db.session.query(ft_planejamento).delete()
            db.session.commit()

            for item in planejameto_ent:  
                if item.di_entregas_id is None:
                    en_sk = -1
                else:   
                    en_sk = item.di_entregas_id

                nova_ft_planejamento = ft_planejamento(di_planejamentos_id = item.di_planejamentos_id,
                                                       di_tempo_ini_id     = item.di_tempo_ini_id,
                                                       di_objetivos_id     = item.di_objetivos_id,
                                                       di_entregas_id      = en_sk)
            
                db.session.add(nova_ft_planejamento)  
            db.session.commit()
            LOGGER.info(f'  ft_planejamento conectada com com di_entregas.')

        end_time = time.perf_counter()
        
        elapsed_time = (end_time - start_time)/60
        LOGGER.info(f'Tempo total de carga da ft_planejamento: {elapsed_time:.2f} minutos.')
        LOGGER.info(f'...')



######################################
# Função para criar a ft_desempenho
###################################

def carga_ft_desempenho(*args):
    """ 
    Preenche a tabela fato ft_desempenho.
    """
    with app.app_context():
        
        start_time = time.perf_counter()

        if 'di_tempo' in args:

            # Limpa tabela ft_desempenho
            db.session.query(ft_desempenho).delete()
            db.session.commit()
            LOGGER.info(f'...')
            LOGGER.info(f'Fato ft_desempenho esvaziada.')

            LOGGER.info(f'Iniciando construção de ft_desempenho, já conectanto com di_tempo.')

    # Montando ft_desempenho a partir de di_trabalhos e juntando com di_tempo, usando data_distribuição como referência (pegando sk da dimensão)
    
            ft_desempenho_tempo = db.session.query(di_trabalhos.id,
                                                   di_trabalhos.di_trabalhos_id,
                                                   di_trabalhos.prazo,
                                                   di_trabalhos.tempo_utilizado,
                                                   label('di_tempo_dist_id', di_tempo.id)) \
                                    .join(di_tempo, cast(di_trabalhos.atividade_data_distribuicao, Date) == cast(di_tempo.db_data, Date)) \
                                    .all()
            
            LOGGER.info(f'  ft_entregas com di_tempo: {len(ft_desempenho_tempo)} registros.')
            for item in ft_desempenho_tempo:  # percorre os resultados do join e cria regisrtros na ft_desempenho, um a um.
                ## Aqui ft_desempenho é criada, pois recebe dados pela primeira vez
                nova_ft_desempenho = ft_desempenho(di_trabalhos_id       = item.di_trabalhos_id,
                                                   di_tempo_dist_id      = item.di_tempo_dist_id,
                                                   di_unidades_id        = -1,
                                                   di_usuarios_id        = -1,
                                                   di_planos_entregas_id = -1,
                                                   di_planos_trabalho_id = -1,
                                                   di_avaliacao_id       = -1,
                                                   di_entregas_id        = -1,
                                                   di_objetivos_id       = -1,
                                                   di_processos_id       = -1,
                                                   prazo                 = item.prazo,
                                                   tempo_utilizado       = item.tempo_utilizado)
                
                db.session.add(nova_ft_desempenho)  
            db.session.commit()
            LOGGER.info(f'  ft_desempenho criada e conectada com di_tempo.')

    # ft_desempenho com di_unidades e di_usuarios

        if 'di_unidades_e_di_usuarios' in args:
            LOGGER.info(f'Iniciando ligação da ft_desempenho com di_unidades e di_usuarios.')
            # Juntando referência a usuarios e unidades (pegando chaves substitutas)
            desempenho_usu_unid = db.session.query(di_usuarios.di_usuarios_id,
                                                   di_unidades.di_unidades_id,
                                                   ft_desempenho.di_trabalhos_id,
                                                   ft_desempenho.di_tempo_dist_id,
                                                   ft_desempenho.di_planos_entregas_id,
                                                   ft_desempenho.di_planos_trabalho_id,
                                                   ft_desempenho.di_avaliacao_id,
                                                   ft_desempenho.di_entregas_id,
                                                   ft_desempenho.di_objetivos_id,
                                                   ft_desempenho.di_processos_id,
                                                   ft_desempenho.prazo,
                                                   ft_desempenho.tempo_utilizado)\
                                .join(di_trabalhos, di_trabalhos.di_trabalhos_id == ft_desempenho.di_trabalhos_id)\
                                .outerjoin(di_usuarios, di_usuarios.id == di_trabalhos.usuario_id)\
                                .outerjoin(di_unidades, di_unidades.id == di_trabalhos.unidade_id)\
                                .all()
            LOGGER.info(f'  ft_desempenho com di_unidades e di_usuarios: {len(desempenho_usu_unid)} registros.')

            # Limpa tabela ft_desempenho. Ela será recriada a partir da consulta acima
            db.session.query(ft_desempenho).delete()
            db.session.commit()

            for item in desempenho_usu_unid:  
                if item.di_unidades_id is None:
                    un_sk = -1
                else:   
                    un_sk = item.di_unidades_id

                if item.di_usuarios_id is None:
                    us_sk = -1
                else:   
                    us_sk = item.di_usuarios_id 

                nova_ft_desempenho = ft_desempenho(di_planos_trabalho_id = item.di_planos_trabalho_id,
                                                   di_planos_entregas_id = item.di_planos_entregas_id,
                                                   di_avaliacao_id       = item.di_avaliacao_id,
                                                   di_entregas_id        = item.di_entregas_id,
                                                   di_unidades_id        = un_sk,
                                                   di_usuarios_id        = us_sk,
                                                   di_trabalhos_id       = item.di_trabalhos_id,
                                                   di_tempo_dist_id      = item.di_tempo_dist_id,
                                                   di_objetivos_id       = item.di_objetivos_id,
                                                   di_processos_id       = item.di_processos_id,
                                                   prazo                 = item.prazo,
                                                   tempo_utilizado       = item.tempo_utilizado)
            
                db.session.add(nova_ft_desempenho)  
            db.session.commit()
            LOGGER.info(f'  ft_desempenho conectada com com di_unidades e di_usuarios.')

    # ft_desempenho com di_avaliacoes

        if 'di_avaliacoes' in args:
            # Juntando referência a avaliações (pegando chaves substitutas)
            LOGGER.info(f'Iniciando ligação da ft_desempenho com di_avaliacoes.')
            desempenho_aval = db.session.query(di_avaliacoes.di_avaliacao_id,
                                               ft_desempenho.di_usuarios_id,
                                               ft_desempenho.di_unidades_id,
                                               ft_desempenho.di_trabalhos_id,
                                               ft_desempenho.di_entregas_id,
                                               ft_desempenho.di_tempo_dist_id,
                                               ft_desempenho.di_planos_entregas_id,
                                               ft_desempenho.di_planos_trabalho_id,
                                               ft_desempenho.di_objetivos_id,
                                               ft_desempenho.di_processos_id,
                                               ft_desempenho.prazo,
                                               ft_desempenho.tempo_utilizado)\
                                .outerjoin(di_trabalhos, di_trabalhos.di_trabalhos_id == ft_desempenho.di_trabalhos_id)\
                                .outerjoin(di_avaliacoes, di_avaliacoes.id == di_trabalhos.avaliacao_id)\
                                .all()
            LOGGER.info(f'  ft_desempenho com di_avaliacoes: {len(desempenho_aval)} registros.')

            # Limpa tabela ft_desempenho. Ela será recriada a partir da consulta acima
            db.session.query(ft_desempenho).delete()
            db.session.commit()

            for item in desempenho_aval:  
                if item.di_avaliacao_id is None:
                    av_sk = -1
                else:   
                    av_sk = item.di_avaliacao_id

                nova_ft_desempenho = ft_desempenho(di_planos_trabalho_id = item.di_planos_trabalho_id,
                                                   di_planos_entregas_id = item.di_planos_entregas_id,
                                                   di_avaliacao_id       = av_sk,
                                                   di_entregas_id        = item.di_entregas_id,
                                                   di_unidades_id        = item.di_unidades_id,
                                                   di_usuarios_id        = item.di_usuarios_id,
                                                   di_trabalhos_id       = item.di_trabalhos_id,
                                                   di_tempo_dist_id      = item.di_tempo_dist_id,
                                                   di_objetivos_id       = item.di_objetivos_id,
                                                   di_processos_id       = item.di_processos_id,
                                                   prazo                 = item.prazo,
                                                   tempo_utilizado       = item.tempo_utilizado)
            
                db.session.add(nova_ft_desempenho)  
            db.session.commit()
            LOGGER.info(f'  ft_desempenho conectada com com di_avaliacoes.')

    # ft_desempenho com di_entregas

        if 'di_entregas' in args:
            # Juntando referência a entregas (pegando chaves substitutas)
            LOGGER.info(f'Iniciando ligação da ft_desempenho com di_entregas.')
            desempenho_entr = db.session.query(di_entregas.di_entregas_id,
                                               ft_desempenho.di_avaliacao_id,
                                               ft_desempenho.di_usuarios_id,
                                               ft_desempenho.di_unidades_id,
                                               ft_desempenho.di_trabalhos_id,
                                               ft_desempenho.di_tempo_dist_id,
                                               ft_desempenho.di_planos_entregas_id,
                                               ft_desempenho.di_planos_trabalho_id,
                                               ft_desempenho.di_objetivos_id,
                                               ft_desempenho.di_processos_id,
                                               ft_desempenho.prazo,
                                               ft_desempenho.tempo_utilizado)\
                                .outerjoin(di_trabalhos, di_trabalhos.di_trabalhos_id == ft_desempenho.di_trabalhos_id)\
                                .outerjoin(di_entregas, di_entregas.id == di_trabalhos.entrega_id)\
                                .all()
            LOGGER.info(f'  ft_desempenho com di_entregas: {len(desempenho_entr)} registros.')

            # Limpa tabela ft_desempenho. Ela será recriada a partir da consulta acima
            db.session.query(ft_desempenho).delete()
            db.session.commit()

            for item in desempenho_entr:  
                if item.di_entregas_id is None:
                    en_sk = -1
                else:   
                    en_sk = item.di_entregas_id

                nova_ft_desempenho = ft_desempenho(di_planos_trabalho_id = item.di_planos_trabalho_id,
                                                   di_planos_entregas_id = item.di_planos_entregas_id,
                                                   di_entregas_id        = en_sk,
                                                   di_avaliacao_id       = item.di_avaliacao_id,
                                                   di_unidades_id        = item.di_unidades_id,
                                                   di_usuarios_id        = item.di_usuarios_id,
                                                   di_trabalhos_id       = item.di_trabalhos_id,
                                                   di_tempo_dist_id      = item.di_tempo_dist_id,
                                                   di_objetivos_id       = item.di_objetivos_id,
                                                   di_processos_id       = item.di_processos_id,
                                                   prazo                 = item.prazo,
                                                   tempo_utilizado       = item.tempo_utilizado)
            
                db.session.add(nova_ft_desempenho)  
            db.session.commit()
            LOGGER.info(f'  ft_desempenho conectada com com di_entregas.')

    # ft_desempenho com di_planos_entregas

        if 'di_planos_entregas' in args:
            # Juntando referência a planos de entregas (pegando chaves substitutas)
            LOGGER.info(f'Iniciando ligação da ft_desempenho com di_planos_entregas.')
            desempenho_pe = db.session.query(di_planos_entregas.di_planos_entregas_id,
                                             ft_desempenho.di_avaliacao_id,
                                             ft_desempenho.di_usuarios_id,
                                             ft_desempenho.di_unidades_id,
                                             ft_desempenho.di_trabalhos_id,
                                             ft_desempenho.di_tempo_dist_id,
                                             ft_desempenho.di_entregas_id,
                                             ft_desempenho.di_planos_trabalho_id,
                                             ft_desempenho.di_objetivos_id,
                                             ft_desempenho.di_processos_id,
                                             ft_desempenho.prazo,
                                             ft_desempenho.tempo_utilizado)\
                                .outerjoin(di_entregas, di_entregas.di_entregas_id == ft_desempenho.di_entregas_id)\
                                .outerjoin(di_planos_entregas, di_planos_entregas.id == di_entregas.plano_entrega_id)\
                                .all()
            LOGGER.info(f'  ft_desempenho com di_planos_entregas: {len(desempenho_pe)} registros.')

            # Limpa tabela ft_desempenho. Ela será recriada a partir da consulta acima
            db.session.query(ft_desempenho).delete()
            db.session.commit()

            for item in desempenho_pe:  
                if item.di_planos_entregas_id is None:
                    pe_sk = -1
                else:   
                    pe_sk = item.di_planos_entregas_id

                nova_ft_desempenho = ft_desempenho(di_planos_trabalho_id = item.di_planos_trabalho_id,
                                                   di_planos_entregas_id = pe_sk,
                                                   di_entregas_id        = item.di_entregas_id,
                                                   di_avaliacao_id       = item.di_avaliacao_id,
                                                   di_unidades_id        = item.di_unidades_id,
                                                   di_usuarios_id        = item.di_usuarios_id,
                                                   di_trabalhos_id       = item.di_trabalhos_id,
                                                   di_tempo_dist_id      = item.di_tempo_dist_id,
                                                   di_objetivos_id       = item.di_objetivos_id,
                                                   di_processos_id       = item.di_processos_id,
                                                   prazo                 = item.prazo,
                                                   tempo_utilizado       = item.tempo_utilizado)
            
                db.session.add(nova_ft_desempenho)  
            db.session.commit()
            LOGGER.info(f'  ft_desempenho conectada com com di_planos_entregas.')

    # ft_desempenho com di_planos_trabalho

        if 'di_planos_trabalho' in args:
            # Juntando referência a planos de trabalho (pegando chaves substitutas)
            LOGGER.info(f'Iniciando ligação da ft_desempenho com di_planos_trabalho.')
            desempenho_pt = db.session.query(di_planos_trabalho.di_planos_trabalho_id,
                                             ft_desempenho.di_avaliacao_id,
                                             ft_desempenho.di_usuarios_id,
                                             ft_desempenho.di_unidades_id,
                                             ft_desempenho.di_trabalhos_id,
                                             ft_desempenho.di_tempo_dist_id,
                                             ft_desempenho.di_entregas_id,
                                             ft_desempenho.di_planos_entregas_id,
                                             ft_desempenho.di_objetivos_id,
                                             ft_desempenho.di_processos_id,
                                             ft_desempenho.prazo,
                                             ft_desempenho.tempo_utilizado)\
                                .outerjoin(di_trabalhos, di_trabalhos.di_trabalhos_id == ft_desempenho.di_trabalhos_id)\
                                .outerjoin(di_planos_trabalho, di_planos_trabalho.id == di_trabalhos.plano_trabalho_id)\
                                .all()
            LOGGER.info(f'  ft_desempenho com di_planos_trabalho: {len(desempenho_pt)} registros.')

            # Limpa tabela ft_desempenho. Ela será recriada a partir da consulta acima
            db.session.query(ft_desempenho).delete()
            db.session.commit()

            for item in desempenho_pt:  
                if item.di_planos_trabalho_id is None:
                    pt_sk = -1
                else:   
                    pt_sk = item.di_planos_trabalho_id

                nova_ft_desempenho = ft_desempenho(di_planos_trabalho_id = pt_sk,
                                                   di_planos_entregas_id = item.di_planos_entregas_id,
                                                   di_entregas_id        = item.di_entregas_id,
                                                   di_avaliacao_id       = item.di_avaliacao_id,
                                                   di_unidades_id        = item.di_unidades_id,
                                                   di_usuarios_id        = item.di_usuarios_id,
                                                   di_trabalhos_id       = item.di_trabalhos_id,
                                                   di_tempo_dist_id      = item.di_tempo_dist_id,
                                                   di_objetivos_id       = item.di_objetivos_id,
                                                   di_processos_id       = item.di_processos_id,
                                                   prazo                 = item.prazo,
                                                   tempo_utilizado       = item.tempo_utilizado)
            
                db.session.add(nova_ft_desempenho)  
            db.session.commit()
            LOGGER.info(f'  ft_desempenho conectada com com di_planos_trabalho.')

    # ft_desempenho com di_objetivos

        if 'di_objetivos' in args:
            # Juntando referência a objetivos (pegando chaves substitutas)
            LOGGER.info(f'Iniciando ligação da ft_desempenho com di_objetivos.')
            desempenho_obj = db.session.query(di_objetivos.di_objetivos_id,
                                             ft_desempenho.di_planos_trabalho_id,
                                             ft_desempenho.di_avaliacao_id,
                                             ft_desempenho.di_usuarios_id,
                                             ft_desempenho.di_unidades_id,
                                             ft_desempenho.di_trabalhos_id,
                                             ft_desempenho.di_tempo_dist_id,
                                             ft_desempenho.di_entregas_id,
                                             ft_desempenho.di_planos_entregas_id,
                                             ft_desempenho.di_processos_id,
                                             ft_desempenho.prazo,
                                             ft_desempenho.tempo_utilizado)\
                                .outerjoin(di_entregas, di_entregas.di_entregas_id == ft_desempenho.di_entregas_id)\
                                .outerjoin(di_objetivos, di_objetivos.entrega_id == di_entregas.id)\
                                .all()
            LOGGER.info(f'  ft_desempenho com di_objetivos: {len(desempenho_obj)} registros.')

            # Limpa tabela ft_desempenho. Ela será recriada a partir da consulta acima
            db.session.query(ft_desempenho).delete()
            db.session.commit()

            for item in desempenho_obj:  
                if item.di_objetivos_id is None:
                    ob_sk = -1
                else:   
                    ob_sk = item.di_objetivos_id

                nova_ft_desempenho = ft_desempenho(di_planos_trabalho_id = item.di_planos_trabalho_id,
                                                   di_planos_entregas_id = item.di_planos_entregas_id,
                                                   di_entregas_id        = item.di_entregas_id,
                                                   di_avaliacao_id       = item.di_avaliacao_id,
                                                   di_unidades_id        = item.di_unidades_id,
                                                   di_usuarios_id        = item.di_usuarios_id,
                                                   di_trabalhos_id       = item.di_trabalhos_id,
                                                   di_tempo_dist_id      = item.di_tempo_dist_id,
                                                   di_objetivos_id       = ob_sk,
                                                   di_processos_id       = item.di_processos_id,
                                                   prazo                 = item.prazo,
                                                   tempo_utilizado       = item.tempo_utilizado)
            
                db.session.add(nova_ft_desempenho)  
            db.session.commit()
            LOGGER.info(f'  ft_desempenho conectada com com di_objetivos.')

    # ft_desempenho com di_processos

        if 'di_processos' in args:
            # Juntando referência a processos (pegando chaves substitutas)
            LOGGER.info(f'Iniciando ligação da ft_desempenho com di_processos.')
            desempenho_proc = db.session.query(di_processos.di_processos_id,
                                               ft_desempenho.di_planos_trabalho_id,
                                               ft_desempenho.di_avaliacao_id,
                                               ft_desempenho.di_usuarios_id,
                                               ft_desempenho.di_unidades_id,
                                               ft_desempenho.di_trabalhos_id,
                                               ft_desempenho.di_tempo_dist_id,
                                               ft_desempenho.di_entregas_id,
                                               ft_desempenho.di_planos_entregas_id,
                                               ft_desempenho.di_objetivos_id,
                                               ft_desempenho.prazo,
                                               ft_desempenho.tempo_utilizado)\
                                .outerjoin(di_entregas, di_entregas.di_entregas_id == ft_desempenho.di_entregas_id)\
                                .outerjoin(di_processos, di_processos.entrega_id == di_entregas.id)\
                                .all()
            LOGGER.info(f'  ft_desempenho com di_processos: {len(desempenho_proc)} registros.')

            # Limpa tabela ft_desempenho. Ela será recriada a partir da consulta acima
            db.session.query(ft_desempenho).delete()
            db.session.commit()

            for item in desempenho_proc:  
                if item.di_processos_id is None:
                    pr_sk = -1
                else:   
                    pr_sk = item.di_processos_id

                nova_ft_desempenho = ft_desempenho(di_planos_trabalho_id = pt_sk,
                                                   di_planos_entregas_id = item.di_planos_entregas_id,
                                                   di_entregas_id        = item.di_entregas_id,
                                                   di_avaliacao_id       = item.di_avaliacao_id,
                                                   di_unidades_id        = item.di_unidades_id,
                                                   di_usuarios_id        = item.di_usuarios_id,
                                                   di_trabalhos_id       = item.di_trabalhos_id,
                                                   di_tempo_dist_id      = item.di_tempo_dist_id,
                                                   di_objetivos_id       = item.di_objetivos_id,
                                                   di_processos_id       = pr_sk,
                                                   prazo                 = item.prazo,
                                                   tempo_utilizado       = item.tempo_utilizado)
            
                db.session.add(nova_ft_desempenho)  
            db.session.commit()
            LOGGER.info(f'  ft_desempenho conectada com com di_processos.')




        end_time = time.perf_counter()
        
        elapsed_time = (end_time - start_time)/60
        LOGGER.info(f'Tempo total de carga da ft_desempenho: {elapsed_time:.2f} minutos.')
        LOGGER.info(f'...')


@dim_fat.route('/gera_dimensoes', methods=['GET', 'POST'])
def gera_dimensoes():
    """
    +---------------------------------------------------------------------------------------+
    |Gerando as tabelas de dimensão.                                                        |
    +---------------------------------------------------------------------------------------+
    """

    # Define o intervalo de datas para popular a di_tempo a partir de variáveis de ambiente
    data_ini = dt.strptime(os.environ.get('DATA_INI'),'%Y-%m-%d').date()
    data_fim = dt.strptime(os.environ.get('DATA_FIM'),'%Y-%m-%d').date()


    start_time = time.perf_counter()
    
    # Criando a di_tempo
    populando_di_tempo(data_ini, data_fim) 

    # Criando as dimensões
    
    carga_dimensoes()

    end_time = time.perf_counter()
    
    elapsed_time = (end_time - start_time)/60
    LOGGER.info(f'Tempo total de carga das tabelas dimensão: {elapsed_time:.2f} minutos.')

    flash('Tabelas de dimensão geradas com sucesso!','sucesso')

    return render_template ('index.html') 


@dim_fat.route('/gera_fatos/<ft>', methods=['GET', 'POST'])
def gera_fatos(ft):
    """
    +---------------------------------------------------------------------------------------+
    |Gerando as tabelas de fatos.                                                           |
    +---------------------------------------------------------------------------------------+
    """
   
    if ft == 'ft_objetivos':
        # Criando a ft_objetivos em tread separado para agilizar o processo

        thr = Thread(target=carga_ft_objetivos, args=('di_objetivos',
                                                      'di_entregas',
                                                      'di_unidades',
                                                      'di_planejamentos'))
        thr.start()   

        flash('ft_objetivos será gerada em segundo plano!','info')
    

    if ft == 'ft_processos':
        # Criando a ft_processos em tread separado para agilizar o processo

        thr = Thread(target=carga_ft_processos, args=('di_processos',
                                                      'di_cadeia_valor',
                                                      'di_entregas',
                                                      'di_unidades'))
        thr.start()   

        flash('ft_processos será gerada em segundo plano!','info')
    
    
    if ft == 'ft_cadeia_valor':
        # Criando a ft_cadeia_valor em tread separado para agilizar o processo

        thr = Thread(target=carga_ft_cadeia_valor, args=('di_tempo',
                                                         'di_unidades',
                                                         'di_planos_entregas',
                                                         'di_processos'))
        thr.start()   

        flash('ft_cadeia_valor será gerada em segundo plano!','info')
    
    if ft == 'ft_planejamento':
        # Criando a ft_planejamento em tread separado para agilizar o processo

        thr = Thread(target=carga_ft_planejamento, args=('di_tempo',
                                                         'di_objetivos',
                                                         'di_entregas'))
        thr.start()   

        flash('ft_planejamento será gerada em segundo plano!','info')

    if ft == 'ft_desempenho':
        # Criando a ft_desempenho em tread separado para agilizar o processo

        thr = Thread(target=carga_ft_desempenho, args=('di_tempo',
                                                       'di_unidades_e_di_usuarios',
                                                       'di_avaliacoes',
                                                       'di_entregas',
                                                       'di_planos_entregas',
                                                       'di_planos_trabalho',
                                                       'di_objetivos',
                                                       'di_processos'))
        thr.start()   

        flash('ft_desempenho será gerada em segundo plano!','info')    

    return render_template ('index.html') 

# @dim_fat.route('/fraciona_ft_entregas', methods=['GET', 'POST'])
# def fraciona_ft_entregas():
#     """
#     +---------------------------------------------------------------------------------------+
#     |Gerando as tabelas de fatos de forma fracioanda.                                       |
#     +---------------------------------------------------------------------------------------+
#     """
   
#     # Criando a ft_entregas em tread separado para agilizar o processo, permitindo uma dimensão por vez

#     form = FatoForm()

#     form.dimensao.choices = [
#                             ('di_tempo', 'di_tempo'),
#                             ('di_planos_entregas', 'di_planos_entregas'),
#                             ('di_unidades_e_di_usuarios', 'di_unidades_e_di_usuarios'),
#                             ('di_planos_trabalho', 'di_planos_trabalho'),
#                             ('di_avaliacoes', 'di_avaliacoes')
#                             ]   

#     if form.validate_on_submit():

#         dimensao = form.dimensao.data

#         thr = Thread(target=carga_ft_entregas, args=(dimensao,))
#         thr.start()   

#         flash('Fato sendo gerado fracionado em segundo plano!. '+'DI: '+ dimensao,'info')

#         return redirect(url_for('core.index'))

#     return render_template ('fraciona_ft_entregas.html', form=form)

