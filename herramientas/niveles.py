#!/usr/bin/env python3
"""Los seis exámenes de conciencia (niños, jóvenes, novios, adultos, matrimonios, abuelos).

Las preguntas están tomadas de https://www.sansebastianmartir.es/confesion#examen
(Parroquia San Sebastián Mártir). Se agrupan en palabras para el juego de caída y la
selección de cartas; en el chat salen las preguntas de cada palabra que no se haya
marcado como «Nada».

Una pregunta que empieza por «+» pregunta por una virtud o un deber cumplido
(«¿He rezado por la mañana y por la noche?»): en el resumen final se apunta cuando la
respuesta NO es «Muchas veces». El resto se apunta cuando la respuesta no es «Nunca».

Toma como plantilla las páginas de jóvenes ya construidas (2-examen-jovenes y
3-preguntas-jovenes) y escribe las doce páginas. Se ejecuta al final de construir.sh.
"""
import os, re, json

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# sufijo de la URL, nombre (los subtítulos de «Elige tu examen» están en migrar.py), público (para <title>),
# descripción, párrafos de presentación, título de la página de preguntas,
# párrafo extra en las preguntas, palabras [(palabra, descripción, [preguntas])]
NIVELES = [
    {
        "sufijo": "-primaria",
        "nombre": "Niños",
        "para": "niños",
        "intro": [
            "El examen de conciencia es pensar con calma en lo que has hecho, para darte cuenta de en qué no te has portado bien con Dios, con los demás o contigo.",
            "Primero vas a colocar unas palabras según cuánto te pasan: <strong>mucho, regular, poco o nada</strong>. Después te haré unas preguntas sobre lo que hayas elegido.",
            "No pienses mucho, solo sé sincero. Nadie más va a ver tus respuestas.",
        ],
        "h1": "Algunas preguntas para niños como tú",
        "extra": "",
        "palabras": [
            ("NO REZO", "Me olvido de rezar a Dios, a la Virgen o al Ángel de la guarda.",
             ["¿He dejado de rezar mis oraciones a Dios, a la Virgen o al Ángel de la guarda?"]),
            ("SIN MISA", "No voy a Misa el domingo por flojera.",
             ["¿He faltado a Misa los domingos por flojera?"]),
            ("EN LA IGLESIA", "Me porto mal o hablo en la iglesia.",
             ["¿Me he portado mal en la Iglesia o he hablado con otros niños?"]),
            ("NO RESPETAR", "Falto al respeto y al cariño a mi familia o a mis profesores.",
             ["¿He faltado al respeto y cariño hacia familiares y profesores?"]),
            ("DESOBEDIENCIA", "No hago caso a mis padres o les falto al respeto.",
             ["¿He desobedecido a mis padres o les he faltado al respeto de palabra o con el pensamiento?"]),
            ("PELEAS", "Me peleo con mis hermanos o amigos.",
             ["¿Peleo frecuentemente con mis hermanos o amigos?"]),
            ("NO AYUDO EN CASA", "No ayudo en casa o soy desordenado.",
             ["¿He dejado de ayudar en casa, o he sido desordenado con las cosas materiales?"]),
            ("CAPRICHOS", "Como de más o me dejo llevar por caprichos.",
             ["¿He comido más de lo necesario?", "¿Me he dejado llevar por caprichos?"]),
            ("GASTAR DINERO", "Gasto en cosas que no necesito o no devuelvo lo que sobra.",
             ["¿He gastado en cosas innecesarias o no devuelvo el dinero que me sobra de lo que me dejan?"]),
            ("NO COMPARTO", "No doy limosna ni ayudo a quien lo necesita.",
             ["¿No he dado limosna en la Iglesia o a gente necesitada?"]),
            ("A ESCONDIDAS", "Veo o hago cosas que no haría delante de mis padres.",
             ["¿He visto o hecho cosas inconvenientes que no haría delante de mis padres?"]),
            ("PANTALLAS", "Paso mucho tiempo con la tele o los juegos.",
             ["¿Dedico mucho tiempo a la televisión o a los juegos sin estudiar o hacer los deberes?"]),
            ("ROBAR", "Cojo cosas que no son mías.",
             ["¿He robado cosas a mis compañeros o en las tiendas?"]),
            ("MENTIROSO/A", "Digo mentiras.",
             ["¿He dicho mentiras a mis padres, profesores o amigos?"]),
            ("ENVIDIOSO/A", "Me da envidia lo que tienen otros.",
             ["¿He tenido envidia?"]),
            ("ORGULLOSO/A", "Me creo más que los demás.",
             ["¿He sido orgulloso?", "¿He despreciado a otros niños creyéndome más que ellos?"]),
            ("DEBERES", "Hago mal los deberes o no me esfuerzo en estudiar.",
             ["¿He hecho los deberes mal, sin prestar atención, sin esforzarme?",
              "¿Me he olvidado de ofrecerle a Dios mis estudios?",
              "¿He dejado de luchar por sacar buenas calificaciones?"]),
            ("SUPERSTICIÓN", "Juego con cosas supersticiosas.",
             ["¿He jugado con cosas supersticiosas?"]),
            ("COMULGAR MAL", "Comulgo sabiendo que tengo un pecado mortal.",
             ["¿He comulgado sabiendo que tenía algún pecado mortal?"]),
            ("NO PERDONO", "No pido perdón o no perdono a otros.",
             ["¿Me he negado a pedir perdón cuando lo he hecho mal?", "¿Me he negado a perdonar a otros?"]),
            ("MAL EJEMPLO", "Doy mal ejemplo a los demás.",
             ["¿He dado mal ejemplo a los demás?"]),
            ("TRAMPAS", "Hago trampas en los juegos o en el deporte.",
             ["¿He sido injusto o tramposo en los deportes y juegos en casa o en el colegio?"]),
            ("ESTROPEAR", "Trato mal las cosas que no son mías.",
             ["¿He maltratado las cosas que no eran mías?"]),
            ("EGOÍSTA", "No comparto mis cosas.",
             ["¿He sido egoísta y me he negado a compartir mis cosas?"]),
        ],
    },
    {
        "sufijo": "-jovenes",
        "nombre": "Jóvenes",
        "para": "jóvenes",
        "intro": [
            "El examen de conciencia es parar un momento y mirar tu vida con los ojos de Dios: qué ha ido bien y en qué le has fallado a Él, a los demás o a ti mismo desde tu última confesión.",
            "Primero colocarás unas palabras según cuánto han estado presentes en tu vida: <strong>mucho, regular, poco o nada</strong>. Con lo que marques te prepararemos después unas preguntas pensadas para ti.",
            "No le des muchas vueltas: lo importante es ser sincero. Tus respuestas se quedan solo en tu móvil.",
        ],
        "h1": "Algunas preguntas para jóvenes como tú",
        "extra": "",
        "palabras": [
            ("Comulgar mal", "Comulgar en pecado grave o callar pecados en la confesión.",
             ["¿Me he acercado estando en pecado grave o mortal a recibir la Comunión?",
              "¿He callado por vergüenza algún pecado mortal en mis confesiones anteriores?"]),
            ("Dudas de fe", "Dudar o negar la fe, o ponerla en peligro.",
             ["¿He dudado o negado las verdades de la fe católica?",
              "¿He puesto en peligro mi fe leyendo libros o revistas contrarias a la fe católica o he asistido a reuniones de sectas que no son católicas?"]),
            ("Superstición", "Superstición o espiritismo.",
             ["¿He sido supersticioso o practicado el espiritismo?"]),
            ("Blasfemia", "Usar el nombre de Dios en vano, blasfemar o jurar.",
             ["¿He tomado el nombre de Dios en vano?", "¿He blasfemado?", "¿He jurado sin necesidad o sin verdad?"]),
            ("Sin Misa", "Faltar a Misa o no cumplir el ayuno y la abstinencia.",
             ["¿He faltado a Misa los domingos o días festivos por mi culpa y sin una razón grave?",
              "+¿He cumplido los días de ayuno y abstinencia?"]),
            ("Desobediencia", "Desobedecer o mentir a mis padres o superiores.",
             ["¿He desobedecido a mis padres o superiores en materias de importancia?",
              "¿Les he mentido u ocultado la verdad?"]),
            ("Rencor", "Odio, enemistad, no perdonar o hacer daño.",
             ["¿Tengo enemistad, odio o rencor contra alguien?", "¿Rehúso perdonarle?", "¿He causado daño a alguien?"]),
            ("Alcohol y drogas", "Emborracharme, beber con exceso o tomar drogas.",
             ["¿Me he embriagado, bebido con exceso o tomado drogas?"]),
            ("Aborto", "Practicar, aconsejar o facilitar un aborto.",
             ["¿He practicado, aconsejado o facilitado el grave crimen del aborto?"]),
            ("Impureza", "Pensamientos, miradas, conversaciones o actos impuros.",
             ["¿He aceptado pensamientos o miradas impuras?", "¿He visto películas inmorales?",
              "¿He tenido conversaciones vulgares o impuras?",
              "¿He realizado actos impuros? ¿Solo o con otra persona?",
              "¿He tomado píldoras anticonceptivas o preservativos?"]),
            ("Robo", "Quedarme con lo ajeno o no ser honrado.",
             ["¿He tomado dinero o cosas que no son mías? ¿Cuánto?",
              "+¿He restituido o reparado por el daño causado?",
              "+¿He sido honrado en mis negocios?"]),
            ("Mentira", "Decir mentiras.",
             ["¿He dicho mentiras?"]),
            ("Calumnia", "Calumniar, sacar defectos de otros o juzgar sin motivo.",
             ["¿He calumniado o descubierto, sin causa justa, defectos graves de otra persona, aunque sean ciertos, pero no conocidos?",
              "¿He hecho juicios temerarios contra el prójimo?",
              "+¿He reparado el daño que haya podido seguirse?"]),
        ],
    },
    {
        "sufijo": "-novios",
        "nombre": "Novios",
        "para": "novios",
        "intro": [
            "El examen de conciencia es mirar con calma vuestra vida y vuestro noviazgo a la luz del amor de Dios, para reconocer en qué le has fallado a Él, a los demás y a ti mismo desde tu última confesión.",
            "Primero colocarás unas palabras según cuánto han estado presentes en tu vida: <strong>mucho, regular, poco o nada</strong>. Con lo que marques te prepararemos después unas preguntas pensadas para novios.",
            "Lo importante es ser sincero. Tus respuestas se quedan solo en este dispositivo.",
        ],
        "h1": "Algunas preguntas para novios",
        "extra": "",
        "palabras": [
            ("Fe débil", "Una fe poco firme, sin formación ni testimonio.",
             ["+¿Es firme mi fe en Dios?", "+¿Me adhiero firmemente a la doctrina de la Iglesia?",
              "+¿Tengo interés en mi formación cristiana escuchando la Palabra de Dios, evitando cuanto pudiera dañar mi fe?",
              "+¿He manifestado mi condición de cristiano en la vida pública y privada?"]),
            ("Sin oración", "Rezar poco o solo por fuera.",
             ["+¿He rezado por la mañana y por la noche?",
              "¿Mi oración es una auténtica conversación —de mente y corazón— con Dios o un puro rito exterior?",
              "+¿He ofrecido a Dios mis trabajos, dolores y gozos?"]),
            ("Blasfemia", "Ofender el nombre de Dios o jurar en falso.",
             ["¿Tengo reverencia y amor hacia el nombre de Dios o le ofendo con blasfemia, falsos juramentos o usando su nombre en vano?"]),
            ("Sin Misa", "No vivir la Misa del domingo ni confesarme.",
             ["+¿Guardo los domingos y días de fiesta de la Iglesia participando activa, atenta y piadosamente en la Santa Misa?",
              "+¿He cumplido el precepto anual de la confesión?"]),
            ("Familia", "Poca paciencia en casa o poco cuidado de mis padres.",
             ["+¿He contribuido, en el seno de mi familia, al bien y a la alegría de los demás con mi paciencia y verdadero amor?",
              "+¿He sido respetuoso con mis padres, prestándoles atención y ayuda en sus necesidades?"]),
            ("Desprecio", "Despreciar a los débiles, ancianos o extranjeros.",
             ["¿Defiendo en lo que puedo a los marginados, estoy junto a los débiles o, por el contrario, he despreciado a mis prójimos, sobre todo a los ancianos, extranjeros y hombres de otras razas?"]),
            ("Mentira", "Mentiras, calumnias o no guardar un secreto.",
             ["¿He mantenido la verdad y la fidelidad o he perjudicado a alguien con palabras falsas, con calumnias, mentiras o violación de algún secreto?"]),
            ("Estudio y trabajo", "No ser justo, trabajador u honesto.",
             ["+¿En mi estudio o trabajo soy justo, laborioso, honesto?"]),
            ("Impureza", "Pensamientos, deseos o actos impuros; relaciones sexuales.",
             ["¿He sido impuro en mis pensamientos, deseos o conversaciones?",
              "¿He cometido actos impuros solo?", "¿He mantenido relaciones sexuales?",
              "En ese caso, ¿he utilizado anticonceptivos abortivos —píldora del día después, DIU…—?"]),
            ("Aborto", "Cometer, facilitar o incitar al aborto.",
             ["¿He cometido, facilitado o incitado al aborto?"]),
            ("Malas diversiones", "Lecturas, espectáculos o forma de vestir que llevan al pecado.",
             ["¿He mantenido conversaciones, realizado lecturas o asistido a espectáculos y diversiones contrarias a la honestidad humana y cristiana?",
              "¿He incitado al pecado a otros con mi forma de hablar, de vestir, de actuar, etc.?"]),
            ("Contra la conciencia", "Actuar contra mi conciencia por miedo o hipocresía.",
             ["¿He actuado alguna vez contra mi conciencia, por temor o por hipocresía?"]),
        ],
    },
    {
        "sufijo": "",
        "nombre": "Adultos",
        "para": "adultos",
        "intro": [
            "El examen de conciencia es mirar con calma tu vida a la luz del amor de Dios para reconocer en qué le has fallado a Él, a los demás y a ti mismo desde tu última confesión.",
            "Primero colocarás unas palabras según cuánto han estado presentes en tu vida: <strong>mucho, regular, poco o nada</strong>. Con lo que marques te prepararemos después unas preguntas concretas.",
            "No pienses demasiado: lo importante es ser sincero. Tus respuestas se quedan solo en este dispositivo.",
        ],
        "h1": "Algunas preguntas preparadas para ti",
        "extra": "",
        "palabras": [
            ("Dudas de fe", "Dudar o negar las verdades de la fe.",
             ["¿He dudado o negado las verdades de la fe católica?"]),
            ("Superstición", "Superstición o espiritismo.",
             ["¿He practicado la superstición o el espiritismo?"]),
            ("Sacramentos", "Recibirlos indignamente o callar pecados al confesarme.",
             ["¿Me he acercado indignamente a recibir algún sacramento?",
              "¿He callado en la confesión por vergüenza algún pecado mortal?"]),
            ("Blasfemia", "Blasfemar o jurar sin necesidad.",
             ["¿He blasfemado?", "¿He jurado sin necesidad o sin verdad?"]),
            ("Desgana", "Hacer con desgana las cosas de Dios.",
             ["¿Hago con desgana las cosas que se refieren a Dios?"]),
            ("Sin Misa", "Faltar a Misa o no cumplir el ayuno y la abstinencia.",
             ["¿He faltado a Misa los domingos o días festivos?",
              "+¿He cumplido los días de ayuno y abstinencia?"]),
            ("Familia", "Poco respeto y cariño en casa.",
             ["+¿Manifiesto respeto y cariño a mis padres y familiares?",
              "¿Soy amable con los extraños y me falta esa amabilidad en la vida de familia?"]),
            ("Mal ejemplo", "Dar mal ejemplo, corregir con ira, quejarme en casa.",
             ["¿He dado mal ejemplo a las personas que me rodean?", "¿Les corrijo con cólera o injustamente?",
              "+¿Me he preocupado de la formación religiosa y moral de las personas que viven en mi casa o que dependen de mí?",
              "¿Me quejo en casa?"]),
            ("Odio", "Dejar que las diferencias acaben en odio; hacer daño.",
             ["+¿Evito que las diferencias políticas o profesionales degeneren en indisposición, malquerencia u odio hacia las personas?",
              "¿He hecho daño a otros de palabra o de obra?"]),
            ("Rencor", "Guardar rencor o no perdonar.",
             ["¿Guardo odio o rencor contra alguien?", "¿Hay alguien a quien no haya perdonado o desee mal?"]),
            ("Crítica", "Hablar o pensar mal de otros, calumniar.",
             ["¿He descubierto, sin causa justa, defectos graves de otras personas?",
              "¿He hablado o pensado mal de otros?", "¿He calumniado?"]),
            ("Impureza", "Pensamientos, miradas o actos impuros; anticonceptivos.",
             ["¿He aceptado pensamientos o miradas impuras?",
              "¿He realizado actos impuros solo o con otras personas, dentro o fuera del matrimonio?",
              "¿Utilizo anticonceptivos y especialmente métodos abortivos (DIU, píldora del día después)?",
              "+¿Trato de conocer, aceptar y vivir conforme a la doctrina de la Iglesia en esta materia?"]),
            ("Pereza", "Descuidar mis deberes.",
             ["¿He sido perezoso en el cumplimiento de mis deberes?"]),
            ("Dinero", "Falta de honradez, malgastar, no dar limosna.",
             ["+¿He sido honesto en mi trabajo?", "¿He malgastado el dinero?", "+¿Doy limosna según mi posición?"]),
            ("Mentira", "Decir mentiras y no reparar el daño.",
             ["¿He dicho mentiras?", "+¿He reparado el daño que haya podido seguirse?"]),
            ("Trabajo", "No ser ejemplar o cooperar con injusticias.",
             ["+¿Soy ejemplar en mi trabajo?",
              "+¿Estoy dispuesto a sufrir una merma en mi reputación profesional antes de cometer o cooperar formalmente en una injusticia?"]),
            ("Matrimonio", "Falta de sinceridad o deseos impuros.",
             ["+¿Soy honesto y sincero en mi matrimonio?", "¿Consiento pensamientos o deseos impuros?"]),
            ("Respetos humanos", "No dar testimonio cristiano a mi alrededor.",
             ["+¿Me preocupo de influir —con naturalidad y sin respetos humanos— para hacer más cristiano el ambiente a mi alrededor?"]),
        ],
    },
    {
        "sufijo": "-matrimonios",
        "nombre": "Matrimonios",
        "para": "matrimonios",
        "intro": [
            "El examen de conciencia es mirar con calma tu vida, tu matrimonio y tu familia a la luz del amor de Dios, para reconocer en qué le has fallado a Él, a tu esposo o esposa, a tus hijos y a los demás desde tu última confesión.",
            "Primero colocarás unas palabras según cuánto han estado presentes en tu vida: <strong>mucho, regular, poco o nada</strong>. Con lo que marques te prepararemos después unas preguntas pensadas para matrimonios.",
            "Lo importante es ser sincero. Tus respuestas se quedan solo en este dispositivo.",
        ],
        "h1": "Algunas preguntas para matrimonios",
        "extra": "",
        "palabras": [
            ("Sin oración", "No poner a Dios primero ni rezar en familia.",
             ["+¿Procuro amar a Dios sobre todas las cosas?", "¿Rezo todos los días en familia o me callo por vergüenza?"]),
            ("Sin Misa", "Faltar a Misa o hacer que mis hijos falten.",
             ["¿He faltado a Misa en domingo o día de fiesta?", "¿He hecho que mis hijos falten a Misa por mi culpa?"]),
            ("Mis padres", "No cuidar ni honrar a mis padres.",
             ["+¿Obedezco, cuido y honro a mis padres según mi edad y sus necesidades?"]),
            ("Tiempo en familia", "Ser egoísta con mi tiempo de descanso.",
             ["¿Doy tiempo a la familia para cenar juntos, diversiones... o estoy siendo egoísta con mis ratos de descanso?"]),
            ("Malas influencias", "No proteger mi casa de las malas influencias.",
             ["+¿Protejo mi casa y los míos de las malas influencias del ambiente?"]),
            ("Manipulación", "Usar mis enfados para salirme con la mía.",
             ["¿He manipulado con mis estados de ánimo y enfados para que se haga lo que quiero?"]),
            ("Prioridades", "Poner trabajo, amigos o aficiones por delante del matrimonio.",
             ["¿Doy más importancia al trabajo, amigos o aficiones u otras personas que a mi propio matrimonio?"]),
            ("Respeto al cónyuge", "No honrar, escuchar ni compartir con mi esposo/a.",
             ["+¿Honro y respeto a mi esposo/a en todo momento?",
              "+¿He compartido con mi esposo/a mis preocupaciones y alegrías?", "+¿Le escucho con interés?"]),
            ("Educación de los hijos", "Descuidar la educación cristiana de mis hijos.",
             ["+¿Procuro educar cristianamente a mis hijos: enseñándoles la doctrina cristiana, dándoles ejemplo de buenas costumbres, corrigiéndolos y castigándolos cuando lo merecen?"]),
            ("Maltrato", "Maltratar a mi esposo/a o faltar a la fidelidad.",
             ["¿He maltratado a mi esposo/a de palabra o de obra?",
              "+¿Le he guardado la fidelidad que prometí ante el altar?"]),
            ("Discordia", "No buscar la paz en casa; desautorizar a mi esposo/a.",
             ["+¿He procurado conservar la paz y buena armonía en familia, aun cediendo de mi derecho?",
              "¿He desautorizado a mi esposo/a delante de los hijos?"]),
            ("Enfados", "Dejar que los enfados nos separen.",
             ["¿Le he desobedecido en cosa grave?",
              "¿He dejado que los enfados se interpongan entre nosotros sin hablarnos, faltando al respeto, haciendo otros planes?"]),
            ("Dinero", "Gastar en mí lo que es de la familia.",
             ["+¿Soy austero en mis gastos personales sabiendo que mi dinero es de la familia?",
              "+¿Comparto todo lo que gano con mi esposo/a?"]),
            ("Impureza", "Pensamientos o actos impuros; anticonceptivos.",
             ["¿He aceptado pensamientos o miradas impuras?",
              "¿He realizado actos impuros solo o con otras personas?",
              "¿He faltado a la castidad en el matrimonio?",
              "¿He utilizado anticonceptivos y especialmente métodos abortivos (DIU, píldora del día después)?",
              "+¿Trato de conocer, aceptar y vivir conforme a la doctrina de la Iglesia en esta materia?"]),
            ("Juicios", "Mentir, juzgar, difamar o ridiculizar a otros.",
             ["¿He mentido con perjuicio grave para el prójimo?",
              "¿He juzgado mal del prójimo sin suficiente motivo?", "¿He difamado o ridiculizado al prójimo?"]),
            ("Fe del cónyuge", "No ayudar a mi esposo/a a acercarse a Dios.",
             ["+¿He procurado que mi esposo/a se acerque al sacramento de la Confesión?",
              "+¿Rezo por él/ella sabiendo que acercarle a Dios es el mayor acto de amor?"]),
            ("Deseos impuros", "Falta de sinceridad o deseos impuros.",
             ["¿Soy honesto y sincero en mi matrimonio o consiento pensamientos o deseos impuros?"]),
            ("Envidia", "Envidia o compararme sin amar lo que tengo.",
             ["¿He consentido la envidia mala o me comparo innecesariamente sin amar lo que tengo?"]),
        ],
    },
    {
        "sufijo": "-abuelos",
        "nombre": "Abuelos",
        "para": "abuelos",
        "intro": [
            "El examen de conciencia es mirar con calma, y con mucha paz, la propia vida a la luz del amor de Dios, para reconocer en qué le hemos fallado a Él, a la familia y a los demás desde la última confesión.",
            "Primero colocarás unas palabras según cuánto han estado presentes en tu vida: <strong>mucho, regular, poco o nada</strong>. Con lo que marques te prepararemos después unas preguntas pensadas para los mayores.",
            "Sin prisa y con sinceridad. Tus respuestas se quedan solo en este dispositivo.",
        ],
        "h1": "Algunas preguntas para abuelos",
        "extra": "Examínate si te ocurre alguna de estas cosas.",
        "palabras": [
            ("Tibieza", "Conformarme con la mediocridad en las cosas de Dios.",
             ["¿Aceptamos la mediocridad en las cosas de Dios?",
              "¿Vivimos esquivando las cruces que nos santificarían?",
              "¿Tenemos tendencia a confiar más en nosotros mismos que en la gracia?"]),
            ("Crítica a la Iglesia", "Criticar a la Iglesia o a los consagrados.",
             ["¿Tenemos tendencia a criticar a la Iglesia?",
              "¿Contribuimos al desprestigio de las personas consagradas a Dios?"]),
            ("Tacañería", "Ser tacaño con la Iglesia y con los pobres.",
             ["¿Somos tacaños en la ayuda económica a la Iglesia?",
              "¿No damos limosna ni por casualidad?", "¿Exigimos mucho y damos poco?"]),
            ("Misa y confesión", "Llegar tarde a Misa, no confesarme, no ayunar.",
             ["¿Llegamos habitualmente tarde a Misa?", "¿Hemos estado demasiado tiempo sin confesar?",
              "¿Descuidamos el ayuno y la abstinencia?"]),
            ("Sin oración", "Descuidar la oración y la formación.",
             ["¿Descuidamos la oración personal?",
              "¿No procuramos adquirir la debida formación religiosa?"]),
            ("Apostolado", "Pensar que hablar de Dios es cosa de otros.",
             ["¿Damos por supuesto que el apostolado es cosa de los otros?"]),
            ("Familia", "Descuidar al esposo o esposa, a los hijos y a los nietos.",
             ["¿Somos negligentes en la atención debida al esposo o esposa?",
              "¿Somos negligentes en la educación de los hijos y de los nietos, quizá con el pretexto del mucho trabajo?",
              "¿Sólo nos preocupamos de que nuestros hijos nos complazcan, y rara vez les damos una alegría?"]),
            ("Caprichos", "Cargar a los demás con caprichos.",
             ["¿Aumentamos innecesariamente la carga de los demás con caprichos y nuevas necesidades?"]),
            ("Pudor", "Falta de pudor.",
             ["¿Nos falta sentido del pudor?"]),
            ("Orgullo", "Creer que siempre tengo razón; estar siempre enfadado.",
             ["¿Estamos excesivamente seguros de las propias ideas?",
              "¿Nos sentimos como reyes no reconocidos o injustamente destronados, y, en consecuencia, siempre enfadados?",
              "¿Siempre lo vemos todo desde el punto de vista propio?"]),
            ("Inquietud", "Vivir angustiado por el futuro.",
             ["¿Vivimos exageradamente inquietos por el porvenir?"]),
            ("Indiferencia", "No preocuparme del sufrimiento ajeno ni de la injusticia.",
             ["¿No nos preocupa el sufrimiento ajeno ni las injusticias?",
              "¿Carecemos del «sentido del otro»?", "¿Pactamos fácilmente con la injusticia?"]),
            ("Interés", "Ser amable solo cuando me conviene; pasar factura.",
             ["¿Sólo somos amables cuando nos conviene?",
              "¿Solemos pasar factura a los demás, por lo que hacemos o nos parece hacer por ellos?"]),
        ],
    },
]

FUENTE = ('<p class="yc-mini">Preguntas tomadas del examen de conciencia de la '
          '<a href="https://www.sansebastianmartir.es/confesion#examen" target="_blank" rel="noopener">'
          'Parroquia San Sebastián Mártir</a>.</p>')

SUFIJO_RE = r"(?:-[a-z]+)?"


def leer(slug):
    return open(os.path.join(RAIZ, slug, "index.html"), encoding="utf-8").read()


def escribir(slug, s):
    ruta = os.path.join(RAIZ, slug, "index.html")
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    open(ruta, "w", encoding="utf-8").write(s)


def sub1(patron, nuevo, s, flags=0):
    s2, n = re.subn(patron, lambda m: nuevo, s, count=1, flags=flags)
    assert n == 1, patron
    return s2


def rutas(s, suf):
    """Enlaces del camino y destinos: ../2-examen-xxx/ y ../3-preguntas-xxx/ del nivel."""
    s = re.sub(r"(2-examen|3-preguntas)" + SUFIJO_RE + "/", lambda m: m.group(1) + suf + "/", s)
    return s


def cabecera(s, titulo, desc, canonical):
    s = sub1(r"<title>.*?</title>", f"<title>{titulo}</title>", s)
    s = sub1(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{desc}">', s)
    s = sub1(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="https://www.yomeconfieso.es/{canonical}/">', s)
    s = sub1(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{titulo}">', s)
    s = sub1(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{desc}">', s)
    return s


def pagina_examen(plantilla, n):
    suf = n["sufijo"]
    s = rutas(plantilla, suf)
    titulo = f"Examen de conciencia para {n['para']} · yomeconfieso"
    s = cabecera(s, titulo, f"Examen de conciencia interactivo para {n['para']}.", "2-examen" + suf)
    s = sub1(r'<p class="yc-sub">[^<]*</p>', f'<p class="yc-sub">Para {n["para"]}</p>', s)
    intro = "".join(f"<p>{p}</p>" for p in n["intro"])
    s = sub1(r'(?<=<div class="yc-texto yc-lectura" id="examenIntro">).*?(?=<button type="button" class="yc-boton yc-boton-izq" id="empezarExamen">)',
             intro, s)
    s = sub1(r'(?<=<div class="juego-modal-cabecera"><span>Examen de conciencia · )[^<]*', n["nombre"], s)
    palabras = [p for p, _, _ in n["palabras"]]
    lista = ",\n".join("    " + json.dumps(p, ensure_ascii=False) for p in palabras)
    s = sub1(r"const wordList = \[.*?\];", "const wordList = [\n" + lista + "\n            ];", s, re.S)
    descripciones = {p: d for p, d, _ in n["palabras"]}
    s = sub1(r"<script>window\.PALABRAS_EXAMEN = .*?;\n(?:window\.DESCRIPCIONES_EXAMEN = .*?;\n)?",
             "<script>window.PALABRAS_EXAMEN = " + json.dumps(palabras, ensure_ascii=False) + ";\n"
             "window.DESCRIPCIONES_EXAMEN = " + json.dumps(descripciones, ensure_ascii=False) + ";\n", s, re.S)
    return s


def pagina_preguntas(plantilla, n):
    suf = n["sufijo"]
    s = rutas(plantilla, suf)
    s = cabecera(s, "Preguntas del examen · yomeconfieso",
                 f"Preguntas del examen de conciencia para {n['para']}.", "3-preguntas" + suf)
    s = sub1(r"<h1>[^<]*</h1></header>", f"<h1>{n['h1']}</h1></header>", s)
    # párrafo propio del nivel y fuente, justo después de las instrucciones
    s = re.sub(r'<p class="yc-nivel-extra">.*?</p>', "", s)
    s = re.sub(r'<p class="yc-mini">Preguntas tomadas del examen.*?</p>', "", s, flags=re.S)
    extra = (f'<p class="yc-nivel-extra"><strong>{n["extra"]}</strong></p>' if n["extra"] else "") + FUENTE
    s = sub1(r"(?<=<p>Al finalizar verás un botón para continuar con tu preparación\.</p>)", extra, s)
    assert FUENTE in s
    mapa, positivas = [], []
    for palabra, _, preguntas in n["palabras"]:
        limpias = []
        for p in preguntas:
            if p.startswith("+"):
                p = p[1:]
                positivas.append(p)
            limpias.append(p)
        lista = json.dumps(limpias, ensure_ascii=False)
        mapa.append(f"{json.dumps(palabra, ensure_ascii=False)}: {{\n  0: [],\n  1: {lista},\n  2: {lista},\n  3: {lista}\n}}")
    s = sub1(r"const preguntasMap = \{.*?\n\};\n(?:\nconst preguntasPositivas = .*?;\n)?",
             "const preguntasMap = {\n" + ",\n\n".join(mapa) + "\n};\n\n"
             "const preguntasPositivas = new Set(" + json.dumps(positivas, ensure_ascii=False) + ");\n", s, re.S)
    # resumen: «• Muchas veces: ¿pregunta?»; las preguntas sobre virtudes se apuntan si no es «Muchas veces»
    resumen = ('        const apuntar = preguntasPositivas.has(pregunta) ? valor !== "Muchas veces." : valor !== "Nunca.";\n'
               '        if (apuntar) {\n'
               '            textoFinal += "• " + valor.replace(/\\.$/, ":") + " " + pregunta + "\\n";\n'
               '        }')
    s = re.sub(r"        if \(valor !== \"Nunca\.\"\) \{\n            textoFinal \+= .*?\n        \}",
               lambda m: resumen, s, count=1, flags=re.S)
    assert "preguntasPositivas.has(pregunta)" in s
    return s


if __name__ == "__main__":
    examen = leer("2-examen-jovenes")
    preguntas = leer("3-preguntas-jovenes")
    for n in NIVELES:
        escribir("2-examen" + n["sufijo"], pagina_examen(examen, n))
        escribir("3-preguntas" + n["sufijo"], pagina_preguntas(preguntas, n))
        print("ok", n["nombre"], len(n["palabras"]), "palabras",
              sum(len(p) for _, _, p in n["palabras"]), "preguntas")
