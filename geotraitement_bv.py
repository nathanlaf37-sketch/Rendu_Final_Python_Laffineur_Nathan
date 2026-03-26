
from typing import Any, Optional

from qgis.core import QgsProcessing
from qgis.core import QgsProcessingAlgorithm
from qgis.core import QgsProcessingContext
from qgis.core import QgsProcessingFeedback, QgsProcessingMultiStepFeedback
from qgis.core import QgsProcessingParameterVectorLayer
from qgis.core import QgsProcessingParameterMapLayer
from qgis.core import QgsProcessingParameterNumber
from qgis.core import QgsProcessingParameterFeatureSink
from qgis import processing


class Modle(QgsProcessingAlgorithm):

    def initAlgorithm(self, config: Optional[dict[str, Any]] = None):
        self.addParameter(QgsProcessingParameterVectorLayer('communes', 'communes', types=[QgsProcessing.TypeVectorPolygon], defaultValue=None))
        self.addParameter(QgsProcessingParameterMapLayer('csv_bv', 'csv bv', defaultValue=None, types=[QgsProcessing.TypeVector]))
        self.addParameter(QgsProcessingParameterNumber('numero_de_reg', 'numero de reg', type=QgsProcessingParameterNumber.Integer, defaultValue=None))
        self.addParameter(QgsProcessingParameterFeatureSink('couche de sortie', 'couche de sortie', optional=True, type=QgsProcessing.TypeVectorAnyGeometry, createByDefault=True, defaultValue=None))

    def processAlgorithm(self, parameters: dict[str, Any], context: QgsProcessingContext, model_feedback: QgsProcessingFeedback) -> dict[str, Any]:
        # Use a multi-step feedback, so that individual child algorithm progress reports are adjusted for the
        # overall progress through the model
        feedback = QgsProcessingMultiStepFeedback(6, model_feedback)
        results = {}
        outputs = {}

        # sélection des communes de la région
        alg_params = {
            'FIELD': 'insee_reg',
            'INPUT': parameters['communes'],
            'OPERATOR': 0,  # =
            'VALUE': parameters['numero_de_reg'],
            'OUTPUT': QgsProcessing.TEMPORARY_OUTPUT
        }
        outputs['RegCommunes'] = processing.run('native:extractbyattribute', alg_params, context=context, feedback=feedback, is_child_algorithm=True)

        feedback.setCurrentStep(1)
        if feedback.isCanceled():
            return {}

        # sélection des bassins de vie de la région
        alg_params = {
            'FIELD': 'REG',
            'INPUT': parameters['csv_bv'],
            'OPERATOR': 0,  # =
            'VALUE': parameters['numero_de_reg'],
            'OUTPUT': QgsProcessing.TEMPORARY_OUTPUT
        }
        outputs['RegBv'] = processing.run('native:extractbyattribute', alg_params, context=context, feedback=feedback, is_child_algorithm=True)

        feedback.setCurrentStep(2)
        if feedback.isCanceled():
            return {}

        # Joindre les attributs par valeur de champ
        alg_params = {
            'DISCARD_NONMATCHING': True,
            'FIELD': 'insee_com',
            'FIELDS_TO_COPY': [''],
            'FIELD_2': 'CODGEO',
            'INPUT': outputs['RegCommunes']['OUTPUT'],
            'INPUT_2': outputs['RegBv']['OUTPUT'],
            'METHOD': 1,  # Prendre uniquement les attributs de la première entité correspondante (un à un)
            'PREFIX': None,
            'OUTPUT': QgsProcessing.TEMPORARY_OUTPUT
        }
        outputs['JoindreLesAttributsParValeurDeChamp'] = processing.run('native:joinattributestable', alg_params, context=context, feedback=feedback, is_child_algorithm=True)

        feedback.setCurrentStep(3)
        if feedback.isCanceled():
            return {}

        # agrégation des bassins de vie
        alg_params = {
            'AGGREGATES': [{'aggregate': 'concatenate_unique','delimiter': ',','input': '"BV2022"','length': 0,'name': 'BV2022','precision': 0,'sub_type': 0,'type': 10,'type_name': 'text'},{'aggregate': 'concatenate_unique','delimiter': ',','input': '"LIBBV2022"','length': 0,'name': 'LIBBV2022','precision': 0,'sub_type': 0,'type': 10,'type_name': 'text'},{'aggregate': 'concatenate_unique','delimiter': ',','input': '"DEP"','length': 0,'name': 'DEP','precision': 0,'sub_type': 0,'type': 10,'type_name': 'text'},{'aggregate': 'concatenate_unique','delimiter': ',','input': '"REG"','length': 0,'name': 'REG','precision': 0,'sub_type': 0,'type': 10,'type_name': 'text'}],
            'GROUP_BY': 'BV2022',
            'INPUT': outputs['JoindreLesAttributsParValeurDeChamp']['OUTPUT'],
            'OUTPUT': QgsProcessing.TEMPORARY_OUTPUT
        }
        outputs['Agrgationbv'] = processing.run('native:aggregate', alg_params, context=context, feedback=feedback, is_child_algorithm=True)

        feedback.setCurrentStep(4)
        if feedback.isCanceled():
            return {}

        # Agrégation de la population par bassin de vie
        alg_params = {
            'AGGREGATES': [{'aggregate': 'sum','delimiter': ',','input': '"population"','length': 10,'name': 'population','precision': 0,'sub_type': 0,'type': 4,'type_name': 'int8'}],
            'GROUP_BY': 'BV2022',
            'INPUT': outputs['JoindreLesAttributsParValeurDeChamp']['OUTPUT'],
            'OUTPUT': QgsProcessing.TEMPORARY_OUTPUT
        }
        outputs['Agrgationpop'] = processing.run('native:aggregate', alg_params, context=context, feedback=feedback, is_child_algorithm=True)

        feedback.setCurrentStep(5)
        if feedback.isCanceled():
            return {}

        # Joindre les attributs par localisation
        alg_params = {
            'DISCARD_NONMATCHING': True,
            'INPUT': outputs['Agrgationbv']['OUTPUT'],
            'JOIN': outputs['Agrgationpop']['OUTPUT'],
            'JOIN_FIELDS': [''],
            'METHOD': 2,  # Prendre uniquement les attributs de l'entité qui a le plus grand chevauchement (un à un)
            'PREDICATE': [0],  # intersecte
            'PREFIX': None,
            'OUTPUT': parameters['couche de sortie']
        }
        outputs['JoindreLesAttributsParLocalisation'] = processing.run('native:joinattributesbylocation', alg_params, context=context, feedback=feedback, is_child_algorithm=True)
        results['couche de sortie'] = outputs['JoindreLesAttributsParLocalisation']['OUTPUT']
        return results

    def name(self) -> str:
        return 'Géotraitement bassin de vie'

    def displayName(self) -> str:
        return 'Géotraitement bassin de vie'

    def group(self) -> str:
        return ''

    def groupId(self) -> str:
        return ''

    def createInstance(self):
        return self.__class__()
