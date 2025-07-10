class SortableBalloon():

    def balloon_sorting_algorithm(self, balloon_list):
        balloon_list.sort(key=lambda balloon: balloon.score(), reverse=True)
