# -*- coding: utf-8 -*-
# https://docs.qgis.org/3.34/en/docs/user_manual/processing/scripts.html

from qgis.PyQt.QtCore import QCoreApplication, QVariant
import typing
from qgis.core import (
    QgsDistanceArea,
    QgsFeature,
    QgsField,
    QgsGeometry,
    QgsUnitTypes,
    QgsVectorFileWriter,
    QgsVectorLayer,
    QgsWkbTypes,
    QgsProject,
    QgsProcessing,
    QgsProcessingAlgorithm,
    QgsProcessingParameterFeatureSource,
    QgsProcessingParameterFileDestination
    )

from qgis import processing

class CompleteGraphAlgorithm(QgsProcessingAlgorithm):
    """
    This is an example algorithm that takes a vector layer,
    creates some new layers and returns some results.
    """

    def tr(self, string): 
        """
        Returns a translatable string with the self.tr() function.
        """
        return QCoreApplication.translate('Processing', string)

    def createInstance(self):
        # Must return a new copy of your algorithm.
        return CompleteGraphAlgorithm()


    def name(self):
        """
        Returns the unique algorithm name.
        """
        return 'buildcompletegraph'


    def displayName(self):
        """
        Returns the translated algorithm name.
        """
        return self.tr('Build a complete graph')


    def shortHelpString(self):
        """
        Returns a localised short help string for the algorithm.
        """
        return self.tr('Build a complete graph from a point layer in WGS84')


    def initAlgorithm(self, config=None):
        """
        Here we define the inputs and outputs of the algorithm.
        """
        # 'INPUT' is the recommended name for the main input
        # parameter.
        self.addParameter(
            QgsProcessingParameterFeatureSource(
                'INPUT',
                self.tr('Input point layer'),
                types=[QgsProcessing.TypeVectorPoint]
            )
        )

        # 'OUTPUT' is the recommended name for the main output
        # parameter.
        self.addParameter(
            QgsProcessingParameterFileDestination(
                'OUTPUT',
                self.tr('Output complete graph in CSV format'),
                'CSV files (*.csv)'
            )
        )


    def processAlgorithm(self, parameters, context, feedback):
        """
        Here is where the processing itself takes place.
        """
        
        point_layer = self.parameterAsVectorLayer(parameters, 'INPUT', context)   
        csv_file = self.parameterAsFileOutput(parameters, 'OUTPUT', context)
        
        numfeatures = point_layer.featureCount()
        
        # Nombre total de traitements
        total = (numfeatures * numfeatures) - numfeatures
        index = 0
        progress = int(100 * (index / total))
        # Information envoyée sur la barre de progression
        feedback.setProgress(progress)
        
        point_layer_features = point_layer.getFeatures()
        list_of_feature = [feature for feature in point_layer_features]
    
        # Création d'une couche temporaire de type 'LineString'
        complete_graph = QgsVectorLayer('LineString?crs=EPSG:4326', 'complete_graph', 'memory')

        # Un graphe = une table avec les champs 'source', 'target', 'cost' et 'reverse_cost'
        fields = [
            QgsField('source', QVariant.Int), 
            QgsField('target', QVariant.Int), 
            QgsField('cost', QVariant.Double), 
            QgsField('reverse_cost', QVariant.Double)
            ]
    
        complete_graph.dataProvider().addAttributes(fields)
        complete_graph.updateFields()
        
        d = QgsDistanceArea()
        d.setEllipsoid('WGS84')
        
        feedback.pushInfo('Start computing complete graph.')
        
        # Possibilité d'arrêter le processus
        if feedback.isCanceled():
            feedback.reportError('Algorithm aborted.', fatalError = False)
            return {'OUTPUT' : ''}

        for i in range(0, numfeatures):
            src = list_of_feature[i]
            src_point = src.geometry().asPoint()
            src_id = src['OBJECTID']
            
            for j in range(i + 1, numfeatures):
                
                # Possibilité d'arrêter le processus
                if feedback.isCanceled():
                    feedback.reportError('Algorithm aborted.', fatalError = False)
                    return {'OUTPUT' : ''}
                
                dst = list_of_feature[j]
                dst_point = dst.geometry().asPoint()
                dst_id = dst['OBJECTID']
            
                distance = d.measureLine(src_point, dst_point)
                distance_km = d.convertLengthMeasurement(distance, QgsUnitTypes.DistanceKilometers)
                # Création d'une ligne entre ces 2 points
                line_src_dst = QgsGeometry.fromPolylineXY([src_point, dst_point])
                
                # Ajout de la ligne dans la couche 'complete_graph'
                # Create a new feature
                feature = QgsFeature()
                feature.setGeometry(line_src_dst)
                # source = src_id, target = dst_id, cost = distance_km, reverse_cost = distance_km
                feature.setAttributes([src_id, dst_id, distance_km, distance_km])

                # Add the feature to the layer 'complete_graph'
                complete_graph.dataProvider().addFeatures([feature])
                
                index = index + 1
                progress = int(100 * (index / total))
                # Information envoyée sur la barre de progression
                feedback.setProgress(progress)
                
   
        # Return the results
        feedback.pushInfo('Complete graph done.')
        QgsProject.instance().addMapLayer(complete_graph)
        
        # Définition des options de sauvegarde du fichier csv
        save_options = QgsVectorFileWriter.SaveVectorOptions()
        save_options.driverName = "CSV"  # Specify the output format
        save_options.fileEncoding = "UTF-8"  # Specify encoding (optional)
    
        # Création d'un writer pour le fichier csv
        csv_writer = QgsVectorFileWriter.create(
            fileName = csv_file,
            fields = complete_graph.fields(),
            geometryType = QgsWkbTypes.NoGeometry,
            srs = complete_graph.crs(),
            transformContext = QgsProject.instance().transformContext(),
            options = save_options
        )

        # Enregistrement des données dans le fichier csv
        feedback.pushInfo('Saving complete graph in CSV format.')
        if feedback.isCanceled():
                feedback.reportError('Algorithm aborted.', fatalError = False)
                return {'OUTPUT' : ''}
        else:
            for f in complete_graph.getFeatures():
                csv_writer.addFeature(f)
                
                index = index + 1
                progress = int(100 * (index / total))
                # Information envoyée sur la barre de progression
                feedback.setProgress(progress)
                
        
        feedback.pushInfo('Done.')
        
        return {'OUTPUT': csv_file}