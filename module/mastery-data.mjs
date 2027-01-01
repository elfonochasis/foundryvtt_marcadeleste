import { registraDatos } from "./i18n.mjs";
/* GENERADO por tools/gen_mastery_js.py — tablas de maestría en armas del Compendio de reglas (cap. 5). No editar a mano. */
export const MASTERY_TABLES = [
 {
  "title": "Alabarda",
  "names": [
   "Alabarda"
  ],
  "rows": [
   {
    "atk": 0,
    "dmg": "1d6",
    "extra": {}
   },
   {
    "atk": 0,
    "dmg": "1d8",
    "extra": {
     "Enganchar": "0",
     "Desarmar": "0"
    }
   },
   {
    "atk": 2,
    "dmg": "1d10",
    "extra": {
     "Bonificador a la armadura": "-1 contra 1",
     "Enganchar": "-1",
     "Desarmar": "0"
    }
   },
   {
    "atk": 4,
    "dmg": "1d10",
    "extra": {
     "Bonificador a la armadura": "-2 contra 1",
     "Enganchar": "-2",
     "Desviar": "1",
     "Desarmar": "0"
    }
   },
   {
    "atk": 6,
    "dmg": "1d12",
    "extra": {
     "Bonificador a la armadura": "-2 contra 2",
     "Enganchar": "-3",
     "Desviar": "1",
     "Desarmar": "0"
    }
   },
   {
    "atk": 8,
    "dmg": "2d6+2",
    "extra": {
     "Bonificador a la armadura": "-3 contra 2",
     "Enganchar": "-4",
     "Desviar": "2",
     "Desarmar": "0"
    }
   }
  ]
 },
 {
  "title": "Alabarda de sable",
  "names": [
   "Alabarda de sable",
   "Alabarda sable"
  ],
  "rows": [
   {
    "atk": 0,
    "dmg": "1d6",
    "extra": {}
   },
   {
    "atk": 0,
    "dmg": "1d8",
    "extra": {
     "Enganchar": "0",
     "Desarmar": "0"
    }
   },
   {
    "atk": 2,
    "dmg": "1d10",
    "extra": {
     "Bonificador a la armadura": "-1 contra 1",
     "Enganchar": "0",
     "Desarmar": "0"
    }
   },
   {
    "atk": 4,
    "dmg": "1d10",
    "extra": {
     "Bonificador a la armadura": "-2 contra 1",
     "Enganchar": "-1",
     "Desviar": "1",
     "Desarmar": "0"
    }
   },
   {
    "atk": 6,
    "dmg": "1d12",
    "extra": {
     "Bonificador a la armadura": "-2 contra 2",
     "Enganchar": "-2",
     "Desviar": "1",
     "Desarmar": "0"
    }
   },
   {
    "atk": 8,
    "dmg": "2d12+2",
    "extra": {
     "Bonificador a la armadura": "-3 contra 2",
     "Enganchar": "-3",
     "Desviar": "2",
     "Desarmar": "0"
    }
   }
  ]
 },
 {
  "title": "Asspiel, Espotón",
  "names": [
   "Asspiel",
   "Espotón",
   "Espontón"
  ],
  "rows": [
   {
    "atk": 0,
    "dmg": "1d6",
    "extra": {}
   },
   {
    "atk": 0,
    "dmg": "1d8",
    "extra": {
     "Enganchar": "0",
     "Desarmar": "0"
    }
   },
   {
    "atk": 2,
    "dmg": "1d10",
    "extra": {
     "Bonificador a la armadura": "-1 contra 1",
     "Enganchar": "0",
     "Desarmar": "0"
    }
   },
   {
    "atk": 4,
    "dmg": "1d10",
    "extra": {
     "Bonificador a la armadura": "-2 contra 1",
     "Enganchar": "-1",
     "Desviar": "1",
     "Desarmar": "0"
    }
   },
   {
    "atk": 6,
    "dmg": "1d12",
    "extra": {
     "Bonificador a la armadura": "-2 contra 2",
     "Enganchar": "-2",
     "Desviar": "1",
     "Desarmar": "0"
    }
   },
   {
    "atk": 8,
    "dmg": "2d6+2",
    "extra": {
     "Bonificador a la armadura": "-3 contra 2",
     "Enganchar": "-4",
     "Desviar": "-2",
     "Desarmar": "0"
    }
   }
  ]
 },
 {
  "title": "Arco corto",
  "names": [
   "Arco corto"
  ],
  "rows": [
   {
    "atk": -1,
    "dmg": "1d4",
    "extra": {
     "Alcance": "15 metros"
    }
   },
   {
    "atk": 0,
    "dmg": "1d6",
    "extra": {
     "Alcance": "15 metros"
    }
   },
   {
    "atk": 2,
    "dmg": "1d6+2",
    "extra": {
     "Bonificador a la armadura": "-1 contra 1",
     "Pérdida de iniciativa": "A",
     "Alcance": "20 metros"
    }
   },
   {
    "atk": 4,
    "dmg": "1d6+4",
    "extra": {
     "Bonificador a la armadura": "-2 contra 1",
     "Pérdida de iniciativa": "A",
     "Alcance": "25 metros"
    }
   },
   {
    "atk": 6,
    "dmg": "1d8+6",
    "extra": {
     "Bonificador a la armadura": "-2 contra 2",
     "Pérdida de iniciativa": "A",
     "Alcance": "30 metros"
    }
   },
   {
    "atk": 8,
    "dmg": "1d10+8",
    "extra": {
     "Bonificador a la armadura": "-2 contra 2",
     "Pérdida de iniciativa": "A",
     "Alcance": "35 metros"
    }
   }
  ]
 },
 {
  "title": "Arco largo",
  "names": [
   "Arco largo"
  ],
  "rows": [
   {
    "atk": -1,
    "dmg": "1d4",
    "extra": {
     "Alcance": "20 metros"
    }
   },
   {
    "atk": 0,
    "dmg": "1d6",
    "extra": {
     "Alcance": "20 metros"
    }
   },
   {
    "atk": 2,
    "dmg": "1d8+1",
    "extra": {
     "Bonificador a la armadura": "-1 contra 1",
     "Pérdida de iniciativa": "A",
     "Alcance": "30 metros"
    }
   },
   {
    "atk": 4,
    "dmg": "1d10+2",
    "extra": {
     "Bonificador a la armadura": "-2 contra 1",
     "Pérdida de iniciativa": "A",
     "Alcance": "35 metros"
    }
   },
   {
    "atk": 6,
    "dmg": "3d6",
    "extra": {
     "Bonificador a la armadura": "-2 contra 2",
     "Pérdida de iniciativa": "A",
     "Alcance": "40 metros"
    }
   },
   {
    "atk": 8,
    "dmg": "4d4+2",
    "extra": {
     "Bonificador a la armadura": "-2 contra 2",
     "Pérdida de iniciativa": "A",
     "Alcance": "45 metros"
    }
   }
  ]
 },
 {
  "title": "Ballesta ligera",
  "names": [
   "Ballesta ligera"
  ],
  "rows": [
   {
    "atk": -1,
    "dmg": "1d3",
    "extra": {
     "Alcance": "10 metros"
    }
   },
   {
    "atk": 0,
    "dmg": "1d6",
    "extra": {
     "Alcance": "10 metros"
    }
   },
   {
    "atk": 2,
    "dmg": "1d6+2",
    "extra": {
     "Aturdir": "A",
     "Alcance": "15 metros"
    }
   },
   {
    "atk": 4,
    "dmg": "1d8",
    "extra": {
     "Aturdir": "A",
     "Alcance": "20 metros"
    }
   },
   {
    "atk": 6,
    "dmg": "1d10",
    "extra": {
     "Aturdir": "A",
     "Alcance": "25 metros"
    }
   },
   {
    "atk": 8,
    "dmg": "1d12",
    "extra": {
     "Aturdir": "A",
     "Alcance": "30 metros"
    }
   }
  ]
 },
 {
  "title": "Ballesta de mano",
  "names": [
   "Ballesta de mano"
  ],
  "rows": [
   {
    "atk": -1,
    "dmg": "1d3",
    "extra": {
     "Alcance": "5 metros"
    }
   },
   {
    "atk": 0,
    "dmg": "1d4",
    "extra": {
     "Alcance": "5 metros"
    }
   },
   {
    "atk": 2,
    "dmg": "1d4+2",
    "extra": {
     "Aturdir": "A",
     "Alcance": "10 metros"
    }
   },
   {
    "atk": 4,
    "dmg": "1d6",
    "extra": {
     "Aturdir": "A",
     "Alcance": "15 metros"
    }
   },
   {
    "atk": 6,
    "dmg": "1d8",
    "extra": {
     "Aturdir": "A",
     "Alcance": "20 metros"
    }
   },
   {
    "atk": 8,
    "dmg": "1d10",
    "extra": {
     "Aturdir": "A",
     "Alcance": "25 metros"
    }
   }
  ]
 },
 {
  "title": "Ballesta de repetición",
  "names": [
   "Ballesta de repetición"
  ],
  "rows": [
   {
    "atk": -1,
    "dmg": "1d4",
    "extra": {
     "Alcance": "10 metros"
    }
   },
   {
    "atk": 0,
    "dmg": "1d8",
    "extra": {
     "Alcance": "10 metros"
    }
   },
   {
    "atk": 2,
    "dmg": "1d12",
    "extra": {
     "Aturdir": "A",
     "Alcance": "15 metros"
    }
   },
   {
    "atk": 4,
    "dmg": "1d12+2",
    "extra": {
     "Aturdir": "A",
     "Descarga adicional": "1",
     "Alcance": "20 metros"
    }
   },
   {
    "atk": 6,
    "dmg": "1d12+4",
    "extra": {
     "Aturdir": "A",
     "Descarga adicional": "2",
     "Alcance": "25 metros"
    }
   },
   {
    "atk": 8,
    "dmg": "1d12+6",
    "extra": {
     "Aturdir": "A",
     "Descarga adicional": "3",
     "Alcance": "30 metros"
    }
   }
  ]
 },
 {
  "title": "Ballesta pesada",
  "names": [
   "Ballesta pesada"
  ],
  "rows": [
   {
    "atk": -1,
    "dmg": "1d4",
    "extra": {
     "Alcance": "20 metros"
    }
   },
   {
    "atk": 0,
    "dmg": "1d8",
    "extra": {
     "Alcance": "20 metros"
    }
   },
   {
    "atk": 2,
    "dmg": "1d12",
    "extra": {
     "Aturdir": "A",
     "Alcance": "25 metros"
    }
   },
   {
    "atk": 4,
    "dmg": "1d12+2",
    "extra": {
     "Aturdir": "A",
     "Alcance": "30 metros"
    }
   },
   {
    "atk": 6,
    "dmg": "1d12+4",
    "extra": {
     "Aturdir": "A",
     "Alcance": "35 metros"
    }
   },
   {
    "atk": 8,
    "dmg": "1d12+6",
    "extra": {
     "Aturdir": "A",
     "Alcance": "40 metros"
    }
   }
  ]
 },
 {
  "title": "Boleadoras",
  "names": [
   "Boleadoras",
   "Boleadora"
  ],
  "rows": [
   {
    "atk": 0,
    "dmg": "1",
    "extra": {
     "Alcance": "6 metros"
    }
   },
   {
    "atk": 0,
    "dmg": "1d2",
    "extra": {
     "Atrapar": "20",
     "Alcance": "6 metros"
    }
   },
   {
    "atk": 2,
    "dmg": "1d3",
    "extra": {
     "Bonificador a la armadura": "-1 contra 1",
     "Atrapar": "20",
     "Salvación contra atrapar": "-1",
     "Alcance": "8 metros"
    }
   },
   {
    "atk": 4,
    "dmg": "1d3+1",
    "extra": {
     "Bonificador a la armadura": "-2 contra 2",
     "Atrapar": "19",
     "Salvación contra atrapar": "-2",
     "Alcance": "10 metros"
    }
   },
   {
    "atk": 6,
    "dmg": "1d4+1",
    "extra": {
     "Bonificador a la armadura": "-3 contra 3",
     "Atrapar": "18",
     "Salvación contra atrapar": "-3",
     "Alcance": "12 metros"
    }
   },
   {
    "atk": 8,
    "dmg": "1d4+2",
    "extra": {
     "Bonificador a la armadura": "-4 contra 3",
     "Atrapar": "17",
     "Salvación contra atrapar": "-4",
     "Alcance": "14 metros"
    }
   }
  ]
 },
 {
  "title": "Bastón",
  "names": [
   "Bastón"
  ],
  "rows": [
   {
    "atk": 0,
    "dmg": "1d3",
    "extra": {}
   },
   {
    "atk": 0,
    "dmg": "1d6",
    "extra": {}
   },
   {
    "atk": 2,
    "dmg": "1d6+2",
    "extra": {
     "Bonificador a la armadura": "-1 contra 2",
     "Desviar": "1"
    }
   },
   {
    "atk": 4,
    "dmg": "1d8+2",
    "extra": {
     "Bonificador a la armadura": "-2 contra 3",
     "Desviar": "2"
    }
   },
   {
    "atk": 6,
    "dmg": "1d8+4",
    "extra": {
     "Bonificador a la armadura": "-3 contra 3",
     "Desviar": "3"
    }
   },
   {
    "atk": 8,
    "dmg": "1d8+6",
    "extra": {
     "Bonificador a la armadura": "-4 contra 4",
     "Desviar": "4"
    }
   }
  ]
 },
 {
  "title": "Cachiporra",
  "names": [
   "Cachiporra"
  ],
  "rows": [
   {
    "atk": 0,
    "dmg": "1",
    "extra": {}
   },
   {
    "atk": 0,
    "dmg": "1d2",
    "extra": {
     "Noquear": "0"
    }
   },
   {
    "atk": 2,
    "dmg": "1d4",
    "extra": {
     "Noquear": "-1"
    }
   },
   {
    "atk": 4,
    "dmg": "1d4+2",
    "extra": {
     "Noquear": "-2"
    }
   },
   {
    "atk": 6,
    "dmg": "1d4+4",
    "extra": {
     "Noquear": "-3"
    }
   },
   {
    "atk": 8,
    "dmg": "1d4+6",
    "extra": {
     "Noquear": "-4"
    }
   }
  ]
 },
 {
  "title": "Cerbatana",
  "names": [
   "Cerbatana"
  ],
  "rows": [
   {
    "atk": -1,
    "dmg": "",
    "extra": {
     "Salvación por veneno": "0",
     "Alcance": "3 metros"
    }
   },
   {
    "atk": 0,
    "dmg": "",
    "extra": {
     "Salvación por veneno": "0",
     "Alcance": "3 metros"
    }
   },
   {
    "atk": 2,
    "dmg": "",
    "extra": {
     "Salvación por veneno": "-1",
     "Alcance": "4 metros"
    }
   },
   {
    "atk": 4,
    "dmg": "",
    "extra": {
     "Salvación por veneno": "-2",
     "Alcance": "6 metros"
    }
   },
   {
    "atk": 6,
    "dmg": "",
    "extra": {
     "Salvación por veneno": "-3",
     "Alcance": "8 metros"
    }
   },
   {
    "atk": 8,
    "dmg": "",
    "extra": {
     "Salvación por veneno": "-4",
     "Alcance": "10 metros"
    }
   }
  ]
 },
 {
  "title": "Cestus",
  "names": [
   "Cestus"
  ],
  "rows": [
   {
    "atk": 0,
    "dmg": "1",
    "extra": {}
   },
   {
    "atk": 0,
    "dmg": "1d3",
    "extra": {}
   },
   {
    "atk": 2,
    "dmg": "1d4+1",
    "extra": {}
   },
   {
    "atk": 4,
    "dmg": "2d4",
    "extra": {}
   },
   {
    "atk": 6,
    "dmg": "2d4",
    "extra": {}
   },
   {
    "atk": 8,
    "dmg": "3d4",
    "extra": {}
   }
  ]
 },
 {
  "title": "Cimitarra, Maquiahuitl",
  "names": [
   "Cimitarra",
   "Maquiahuitl"
  ],
  "rows": [
   {
    "atk": 0,
    "dmg": "1d4",
    "extra": {}
   },
   {
    "atk": 0,
    "dmg": "1d8",
    "extra": {}
   },
   {
    "atk": 2,
    "dmg": "1d12",
    "extra": {
     "Bonificador a la armadura": "-2 contra 1",
     "Desviar": "1",
     "Desarmar": "0"
    }
   },
   {
    "atk": 4,
    "dmg": "1d12+4",
    "extra": {
     "Bonificador a la armadura": "-2 contra 2",
     "Desviar": "2",
     "Desarmar": "-1",
     "Alcance": "2 metros"
    }
   },
   {
    "atk": 6,
    "dmg": "1d12+6",
    "extra": {
     "Bonificador a la armadura": "-3 contra 3",
     "Desviar": "3",
     "Desarmar": "-2",
     "Alcance": "3 metros"
    }
   },
   {
    "atk": 8,
    "dmg": "1d12+8",
    "extra": {
     "Bonificador a la armadura": "-4 contra 3",
     "Desviar": "4",
     "Desarmar": "-4",
     "Alcance": "5 metros"
    }
   }
  ]
 },
 {
  "title": "Corcesca",
  "names": [
   "Corcesca"
  ],
  "rows": [
   {
    "atk": 0,
    "dmg": "1d6",
    "extra": {}
   },
   {
    "atk": 0,
    "dmg": "1d8",
    "extra": {
     "Enganchar": "0",
     "Desarmar": "0"
    }
   },
   {
    "atk": 2,
    "dmg": "1d10",
    "extra": {
     "Bonificador a la armadura": "-1 contra 1",
     "Enganchar": "-1",
     "Desarmar": "0"
    }
   },
   {
    "atk": 4,
    "dmg": "1d10",
    "extra": {
     "Bonificador a la armadura": "-2 contra 1",
     "Enganchar": "-1",
     "Desviar": "1",
     "Desarmar": "0"
    }
   },
   {
    "atk": 6,
    "dmg": "1d12",
    "extra": {
     "Bonificador a la armadura": "-2 contra 2",
     "Enganchar": "-2",
     "Desviar": "1",
     "Desarmar": "0"
    }
   },
   {
    "atk": 8,
    "dmg": "2d6+2",
    "extra": {
     "Bonificador a la armadura": "-3 contra 2",
     "Enganchar": "-3",
     "Desviar": "2",
     "Desarmar": "0"
    }
   }
  ]
 },
 {
  "title": "Cuchillo de brecha, Naginata",
  "names": [
   "Cuchillo de brecha",
   "Naginata"
  ],
  "rows": [
   {
    "atk": 0,
    "dmg": "1d6",
    "extra": {}
   },
   {
    "atk": 0,
    "dmg": "1d8",
    "extra": {
     "Desmontar": "A"
    }
   },
   {
    "atk": 2,
    "dmg": "1d10",
    "extra": {
     "Bonificador a la armadura": "-1 contra 1",
     "Desmontar": "A"
    }
   },
   {
    "atk": 4,
    "dmg": "1d10",
    "extra": {
     "Bonificador a la armadura": "-2 contra 1",
     "Desmontar": "A",
     "Desviar": "1"
    }
   },
   {
    "atk": 6,
    "dmg": "1d12",
    "extra": {
     "Bonificador a la armadura": "-2 contra 2",
     "Desmontar": "A",
     "Desviar": "1"
    }
   },
   {
    "atk": 8,
    "dmg": "1d12+2",
    "extra": {
     "Bonificador a la armadura": "-3 contra 2",
     "Desmontar": "A",
     "Desviar": "2"
    }
   }
  ]
 },
 {
  "title": "Daga, Daga de plata, Kris",
  "names": [
   "Daga",
   "Daga de plata",
   "Kris"
  ],
  "rows": [
   {
    "atk": 0,
    "dmg": "1d2",
    "extra": {}
   },
   {
    "atk": 0,
    "dmg": "1d4",
    "extra": {
     "Alcance": "3 metros"
    }
   },
   {
    "atk": 2,
    "dmg": "1d6",
    "extra": {
     "Bonificador a la armadura": "-1 contra 1",
     "Doble daño": "20",
     "Alcance": "4 metros"
    }
   },
   {
    "atk": 4,
    "dmg": "1d8",
    "extra": {
     "Bonificador a la armadura": "-2 contra 2",
     "Doble daño": "19",
     "Alcance": "5 metros"
    }
   },
   {
    "atk": 6,
    "dmg": "1d8+2",
    "extra": {
     "Bonificador a la armadura": "-2 contra 2",
     "Doble daño": "18",
     "Alcance": "6 metros"
    }
   },
   {
    "atk": 8,
    "dmg": "1d8+4",
    "extra": {
     "Bonificador a la armadura": "-3 contra 2",
     "Doble daño": "17",
     "Alcance": "7 metros"
    }
   }
  ]
 },
 {
  "title": "Espada bastarda",
  "names": [
   "Espada bastarda"
  ],
  "rows": [
   {
    "atk": 0,
    "dmg": "1d4",
    "extra": {}
   },
   {
    "atk": 0,
    "dmg": "1d8+1",
    "extra": {}
   },
   {
    "atk": 2,
    "dmg": "1d8+2",
    "extra": {
     "Desviar": "1"
    }
   },
   {
    "atk": 4,
    "dmg": "1d10+2",
    "extra": {
     "Desviar": "1",
     "Alcance": "2 metros"
    }
   },
   {
    "atk": 6,
    "dmg": "1d12+6",
    "extra": {
     "Desviar": "2",
     "Alcance": "2 metros"
    }
   },
   {
    "atk": 8,
    "dmg": "1d12+10",
    "extra": {
     "Desviar": "3",
     "Alcance": "3 metros"
    }
   }
  ]
 },
 {
  "title": "Espada de dos manos, Dadao",
  "names": [
   "Espada de dos manos",
   "Dadao"
  ],
  "rows": [
   {
    "atk": 0,
    "dmg": "1d6",
    "extra": {}
   },
   {
    "atk": 0,
    "dmg": "1d10",
    "extra": {}
   },
   {
    "atk": 3,
    "dmg": "2d6",
    "extra": {
     "Aturdir": "A",
     "Desviar": "1"
    }
   },
   {
    "atk": 4,
    "dmg": "2d8+2",
    "extra": {
     "Aturdir": "A",
     "Desviar": "2"
    }
   },
   {
    "atk": 6,
    "dmg": "3d6+3",
    "extra": {
     "Aturdir": "A",
     "Desviar": "2"
    }
   },
   {
    "atk": 8,
    "dmg": "3d6+6",
    "extra": {
     "Aturdir": "A",
     "Desviar": "3"
    }
   }
  ]
 },
 {
  "title": "Espada corta, Khopesh, Wakizashi, Kukri losong",
  "names": [
   "Espada corta",
   "Khopesh",
   "Wakizashi",
   "Kukri losong",
   "Espada khopesh",
   "Kukri"
  ],
  "rows": [
   {
    "atk": 0,
    "dmg": "1d3",
    "extra": {}
   },
   {
    "atk": 0,
    "dmg": "1d6",
    "extra": {}
   },
   {
    "atk": 2,
    "dmg": "1d6+2",
    "extra": {
     "Bonificador a la armadura": "-1 contra 1",
     "Desviar": "1",
     "Desarmar": "-1"
    }
   },
   {
    "atk": 4,
    "dmg": "1d6+4",
    "extra": {
     "Bonificador a la armadura": "-2 contra 2",
     "Desviar": "2",
     "Desarmar": "-2",
     "Alcance": "3 metros"
    }
   },
   {
    "atk": 6,
    "dmg": "1d6+6",
    "extra": {
     "Bonificador a la armadura": "-2 contra 3",
     "Desviar": "3",
     "Desarmar": "-4",
     "Alcance": "5 metros"
    }
   },
   {
    "atk": 8,
    "dmg": "1d6+8",
    "extra": {
     "Bonificador a la armadura": "-3 contra 3",
     "Desviar": "3",
     "Desarmar": "-6",
     "Alcance": "7 metros"
    }
   }
  ]
 },
 {
  "title": "Espada larga",
  "names": [
   "Espada larga"
  ],
  "rows": [
   {
    "atk": 0,
    "dmg": "1d4",
    "extra": {}
   },
   {
    "atk": 0,
    "dmg": "1d8",
    "extra": {}
   },
   {
    "atk": 2,
    "dmg": "1d12",
    "extra": {
     "Bonificador a la armadura": "-2 contra 1",
     "Desviar": "1",
     "Desarmar": "0"
    }
   },
   {
    "atk": 4,
    "dmg": "2d8",
    "extra": {
     "Bonificador a la armadura": "-2 contra 2",
     "Desviar": "2",
     "Desarmar": "-1",
     "Alcance": "2 metros"
    }
   },
   {
    "atk": 6,
    "dmg": "2d8+4",
    "extra": {
     "Bonificador a la armadura": "-3 contra 3",
     "Desviar": "2",
     "Desarmar": "-2",
     "Alcance": "3 metros"
    }
   },
   {
    "atk": 8,
    "dmg": "2d8+6",
    "extra": {
     "Bonificador a la armadura": "-4 contra 3",
     "Desviar": "3",
     "Desarmar": "-4",
     "Alcance": "5 metros"
    }
   }
  ]
 },
 {
  "title": "Garrote",
  "names": [
   "Garrote"
  ],
  "rows": [
   {
    "atk": 0,
    "dmg": "1d2",
    "extra": {}
   },
   {
    "atk": 0,
    "dmg": "1d4",
    "extra": {}
   },
   {
    "atk": 2,
    "dmg": "1d6+1",
    "extra": {
     "Bonificador a la armadura": "-1 contra 2",
     "Desviar": "1"
    }
   },
   {
    "atk": 4,
    "dmg": "1d6+3",
    "extra": {
     "Bonificador a la armadura": "-2 contra 2",
     "Desviar": "1",
     "Alcance": "3 metros"
    }
   },
   {
    "atk": 6,
    "dmg": "1d6+5",
    "extra": {
     "Bonificador a la armadura": "-3 contra 3",
     "Desviar": "2",
     "Alcance": "3 metros"
    }
   },
   {
    "atk": 8,
    "dmg": "1d6+6",
    "extra": {
     "Bonificador a la armadura": "-4 contra 4",
     "Desviar": "2",
     "Alcance": "5 metros"
    }
   }
  ]
 },
 {
  "title": "Hacha de mano",
  "names": [
   "Hacha de mano",
   "Hacha arrojadiza"
  ],
  "rows": [
   {
    "atk": 0,
    "dmg": "1d3",
    "extra": {
     "Alcance": "3 metros"
    }
   },
   {
    "atk": 0,
    "dmg": "1d6",
    "extra": {
     "Alcance": "3 metros"
    }
   },
   {
    "atk": 2,
    "dmg": "1d6+2",
    "extra": {
     "Alcance": "4 metros"
    }
   },
   {
    "atk": 4,
    "dmg": "1d6+3",
    "extra": {
     "Alcance": "6 metros"
    }
   },
   {
    "atk": 6,
    "dmg": "1d6+4",
    "extra": {
     "Alcance": "8 metros"
    }
   },
   {
    "atk": 8,
    "dmg": "1d6+6",
    "extra": {
     "Alcance": "10 metros"
    }
   }
  ]
 },
 {
  "title": "Hacha de asta o de petos",
  "names": [
   "Hacha de asta o de petos",
   "Hacha de asta",
   "Hacha de petos"
  ],
  "rows": [
   {
    "atk": 0,
    "dmg": "1d6",
    "extra": {}
   },
   {
    "atk": 0,
    "dmg": "1d10",
    "extra": {}
   },
   {
    "atk": 2,
    "dmg": "1d12",
    "extra": {
     "Bonificador a la armadura": "-1 contra 1",
     "Desviar": "1"
    }
   },
   {
    "atk": 4,
    "dmg": "1d12+4",
    "extra": {
     "Bonificador a la armadura": "-2 contra 1",
     "Desviar": "1"
    }
   },
   {
    "atk": 6,
    "dmg": "1d12+6",
    "extra": {
     "Bonificador a la armadura": "-2 contra 2",
     "Desviar": "2"
    }
   },
   {
    "atk": 8,
    "dmg": "1d12+8",
    "extra": {
     "Bonificador a la armadura": "-3 contra 2",
     "Desviar": "2"
    }
   }
  ]
 },
 {
  "title": "Hacha de combate o batalla",
  "names": [
   "Hacha de combate o batalla",
   "Hacha de combate",
   "Hacha de batalla"
  ],
  "rows": [
   {
    "atk": 0,
    "dmg": "1d4",
    "extra": {}
   },
   {
    "atk": 0,
    "dmg": "1d8",
    "extra": {}
   },
   {
    "atk": 2,
    "dmg": "1d8+2",
    "extra": {
     "Pérdida de iniciativa": "A"
    }
   },
   {
    "atk": 4,
    "dmg": "1d8+4",
    "extra": {
     "Pérdida de iniciativa": "A",
     "Alcance": "2 metros"
    }
   },
   {
    "atk": 6,
    "dmg": "1d8+6",
    "extra": {
     "Pérdida de iniciativa": "A",
     "Aturdir": "A",
     "Alcance": "4 metros"
    }
   },
   {
    "atk": 8,
    "dmg": "1d8+8",
    "extra": {
     "Pérdida de iniciativa": "A",
     "Aturdir": "A",
     "Alcance": "6 metros"
    }
   }
  ]
 },
 {
  "title": "Katana",
  "names": [
   "Katana"
  ],
  "rows": [
   {
    "atk": 0,
    "dmg": "1d4",
    "extra": {}
   },
   {
    "atk": 0,
    "dmg": "1d10",
    "extra": {}
   },
   {
    "atk": 2,
    "dmg": "1d12+2",
    "extra": {
     "Bonificador a la armadura": "-2 contra 1",
     "Desviar": "1",
     "Desarmar": "0"
    }
   },
   {
    "atk": 4,
    "dmg": "2d8+2",
    "extra": {
     "Bonificador a la armadura": "-2 contra 2",
     "Desviar": "2",
     "Desarmar": "-1",
     "Alcance": "2 metros"
    }
   },
   {
    "atk": 6,
    "dmg": "2d8+4",
    "extra": {
     "Bonificador a la armadura": "-3 contra 3",
     "Desviar": "3",
     "Desarmar": "-2",
     "Alcance": "3 metros"
    }
   },
   {
    "atk": 8,
    "dmg": "2d8+6",
    "extra": {
     "Bonificador a la armadura": "-4 contra 3",
     "Desviar": "3",
     "Desarmar": "-4",
     "Alcance": "5 metros"
    }
   }
  ]
 },
 {
  "title": "Lanza, Yari, Arpón",
  "names": [
   "Lanza",
   "Yari",
   "Arpón"
  ],
  "rows": [
   {
    "atk": 0,
    "dmg": "1d4",
    "extra": {
     "Alcance": "6 metros"
    }
   },
   {
    "atk": 0,
    "dmg": "1d6",
    "extra": {
     "Desmontar": "A",
     "Alcance": "6 metros"
    }
   },
   {
    "atk": 2,
    "dmg": "1d6+2",
    "extra": {
     "Desmontar": "A",
     "Ensartar": "4 DG",
     "Alcance": "6 metros"
    }
   },
   {
    "atk": 4,
    "dmg": "2d4+2",
    "extra": {
     "Desmontar": "A",
     "Ensartar": "7 DG",
     "Alcance": "8 metros"
    }
   },
   {
    "atk": 6,
    "dmg": "2d4+4",
    "extra": {
     "Desmontar": "A",
     "Ensartar": "9 DG",
     "Alcance": "10 metros"
    }
   },
   {
    "atk": 8,
    "dmg": "2d4+6",
    "extra": {
     "Desmontar": "A",
     "Ensartar": "14 DG",
     "Alcance": "12 metros"
    }
   }
  ]
 },
 {
  "title": "Lanza de justa",
  "names": [
   "Lanza de justa",
   "Lanza de caballería"
  ],
  "rows": [
   {
    "atk": 0,
    "dmg": "1d6",
    "extra": {
     "Cargar": "A"
    }
   },
   {
    "atk": 0,
    "dmg": "1d10",
    "extra": {
     "Cargar": "A"
    }
   },
   {
    "atk": 2,
    "dmg": "1d10+3",
    "extra": {
     "Cargar": "A"
    }
   },
   {
    "atk": 4,
    "dmg": "1d10+7",
    "extra": {
     "Cargar": "A"
    }
   },
   {
    "atk": 6,
    "dmg": "1d8+10",
    "extra": {
     "Cargar": "A"
    }
   },
   {
    "atk": 8,
    "dmg": "1d6+12",
    "extra": {
     "Cargar": "A"
    }
   }
  ]
 },
 {
  "title": "Látigo",
  "names": [
   "Látigo"
  ],
  "rows": [
   {
    "atk": 0,
    "dmg": "1",
    "extra": {}
   },
   {
    "atk": 0,
    "dmg": "1d2",
    "extra": {
     "Atrapar": "20"
    }
   },
   {
    "atk": 2,
    "dmg": "1d4",
    "extra": {
     "Atrapar": "20"
    }
   },
   {
    "atk": 4,
    "dmg": "1d4+1",
    "extra": {
     "Atrapar": "19"
    }
   },
   {
    "atk": 6,
    "dmg": "1d4+2",
    "extra": {
     "Atrapar": "18"
    }
   },
   {
    "atk": 8,
    "dmg": "1d4+3",
    "extra": {
     "Atrapar": "17"
    }
   }
  ]
 },
 {
  "title": "Martillo ligero",
  "names": [
   "Martillo ligero"
  ],
  "rows": [
   {
    "atk": 0,
    "dmg": "1d2",
    "extra": {
     "Alcance": "3 metros"
    }
   },
   {
    "atk": 0,
    "dmg": "1d4",
    "extra": {
     "Alcance": "3 metros"
    }
   },
   {
    "atk": 2,
    "dmg": "1d4",
    "extra": {
     "Aturdir": "A",
     "Alcance": "3 metros"
    }
   },
   {
    "atk": 4,
    "dmg": "1d6",
    "extra": {
     "Aturdir": "A",
     "Alcance": "4 metros"
    }
   },
   {
    "atk": 6,
    "dmg": "1d8",
    "extra": {
     "Aturdir": "A",
     "Alcance": "6 metros"
    }
   },
   {
    "atk": 8,
    "dmg": "1d10",
    "extra": {
     "Aturdir": "A",
     "Alcance": "8 metros"
    }
   }
  ]
 },
 {
  "title": "Martillo pesado, Mangual",
  "names": [
   "Martillo pesado",
   "Mangual"
  ],
  "rows": [
   {
    "atk": 0,
    "dmg": "1d4",
    "extra": {}
   },
   {
    "atk": 0,
    "dmg": "1d6",
    "extra": {}
   },
   {
    "atk": 2,
    "dmg": "1d6+2",
    "extra": {}
   },
   {
    "atk": 4,
    "dmg": "1d8+2",
    "extra": {
     "Alcance": "2 metros"
    }
   },
   {
    "atk": 6,
    "dmg": "1d8+4",
    "extra": {
     "Alcance": "4 metros"
    }
   },
   {
    "atk": 8,
    "dmg": "1d10+5",
    "extra": {
     "Alcance": "6 metros"
    }
   }
  ]
 },
 {
  "title": "Nunchaku",
  "names": [
   "Nunchaku"
  ],
  "rows": [
   {
    "atk": 0,
    "dmg": "1",
    "extra": {}
   },
   {
    "atk": 0,
    "dmg": "1d4",
    "extra": {}
   },
   {
    "atk": 2,
    "dmg": "1d4",
    "extra": {
     "Desviar": "1"
    }
   },
   {
    "atk": 4,
    "dmg": "1d6",
    "extra": {
     "Desviar": "1"
    }
   },
   {
    "atk": 6,
    "dmg": "1d6+2",
    "extra": {
     "Desviar": "2"
    }
   },
   {
    "atk": 8,
    "dmg": "1d6+4",
    "extra": {
     "Desviar": "3"
    }
   }
  ]
 },
 {
  "title": "Maza, Lucero del Alba",
  "names": [
   "Maza",
   "Lucero del Alba"
  ],
  "rows": [
   {
    "atk": 0,
    "dmg": "1d3",
    "extra": {}
   },
   {
    "atk": 0,
    "dmg": "1d6",
    "extra": {}
   },
   {
    "atk": 2,
    "dmg": "2d4",
    "extra": {
     "Bonificador a la armadura": "-1 contra 1"
    }
   },
   {
    "atk": 4,
    "dmg": "1d8+2",
    "extra": {
     "Bonificador a la armadura": "-2 contra 2",
     "Alcance": "3 metros"
    }
   },
   {
    "atk": 6,
    "dmg": "1d10+2",
    "extra": {
     "Bonificador a la armadura": "-3 contra 3",
     "Alcance": "4 metros"
    }
   },
   {
    "atk": 8,
    "dmg": "1d12+2",
    "extra": {
     "Bonificador a la armadura": "-4 contra 3",
     "Alcance": "6 metros"
    }
   }
  ]
 },
 {
  "title": "Partesana, Pico de Grajo",
  "names": [
   "Partesana",
   "Pico de Grajo"
  ],
  "rows": [
   {
    "atk": 0,
    "dmg": "1d6",
    "extra": {}
   },
   {
    "atk": 0,
    "dmg": "1d8",
    "extra": {
     "Enganchar": "0",
     "Desmontar": "A"
    }
   },
   {
    "atk": 2,
    "dmg": "1d12+2",
    "extra": {
     "Bonificador a la armadura": "-2 contra 1",
     "Enganchar": "-1",
     "Desmontar": "A"
    }
   },
   {
    "atk": 4,
    "dmg": "1d12+4",
    "extra": {
     "Bonificador a la armadura": "-2 contra 2",
     "Enganchar": "-2",
     "Desmontar": "A"
    }
   },
   {
    "atk": 6,
    "dmg": "2d10",
    "extra": {
     "Bonificador a la armadura": "-3 contra 2",
     "Enganchar": "-3",
     "Desmontar": "A"
    }
   },
   {
    "atk": 8,
    "dmg": "2d12",
    "extra": {
     "Bonificador a la armadura": "-3 contra 3",
     "Enganchar": "-4",
     "Desmontar": "A"
    }
   }
  ]
 },
 {
  "title": "Pica ligera",
  "names": [
   "Pica ligera"
  ],
  "rows": [
   {
    "atk": 0,
    "dmg": "1d4",
    "extra": {}
   },
   {
    "atk": 0,
    "dmg": "1d6",
    "extra": {
     "Desmontar": "A"
    }
   },
   {
    "atk": 2,
    "dmg": "1d10+2",
    "extra": {
     "Bonificador a la armadura": "-2 contra 1",
     "Ensartar": "4 DG",
     "Desmontar": "A"
    }
   },
   {
    "atk": 4,
    "dmg": "1d10+4",
    "extra": {
     "Bonificador a la armadura": "-2 contra 2",
     "Ensartar": "7 DG",
     "Desmontar": "A"
    }
   },
   {
    "atk": 6,
    "dmg": "1d10+6",
    "extra": {
     "Bonificador a la armadura": "-3 contra 2",
     "Ensartar": "9 DG",
     "Desmontar": "A"
    }
   },
   {
    "atk": 8,
    "dmg": "2d10",
    "extra": {
     "Bonificador a la armadura": "-3 contra 3",
     "Desmontar": "A"
    }
   }
  ]
 },
 {
  "title": "Martillo de Kondor, Kama",
  "names": [
   "Martillo de Kondor",
   "Kama"
  ],
  "rows": [
   {
    "atk": 0,
    "dmg": "1d2",
    "extra": {
     "Alcance": "3 metros"
    }
   },
   {
    "atk": 0,
    "dmg": "1d4",
    "extra": {
     "Alcance": "3 metros"
    }
   },
   {
    "atk": 2,
    "dmg": "1d4",
    "extra": {
     "Aturdir": "A",
     "Alcance": "4 metros"
    }
   },
   {
    "atk": 4,
    "dmg": "1d6",
    "extra": {
     "Aturdir": "A",
     "Alcance": "6 metros"
    }
   },
   {
    "atk": 6,
    "dmg": "1d8",
    "extra": {
     "Aturdir": "A",
     "Alcance": "8 metros"
    }
   },
   {
    "atk": 8,
    "dmg": "1d10",
    "extra": {
     "Aturdir": "A",
     "Alcance": "10 metros"
    }
   }
  ]
 },
 {
  "title": "Sai",
  "names": [
   "Sai"
  ],
  "rows": [
   {
    "atk": 0,
    "dmg": "1d4",
    "extra": {
     "Alcance": "4 metros"
    }
   },
   {
    "atk": 0,
    "dmg": "1d6",
    "extra": {
     "Alcance": "4 metros"
    }
   },
   {
    "atk": 2,
    "dmg": "1d6",
    "extra": {
     "Desviar": "1",
     "Alcance": "4 metros"
    }
   },
   {
    "atk": 4,
    "dmg": "1d6+2",
    "extra": {
     "Desviar": "2",
     "Alcance": "6 metros"
    }
   },
   {
    "atk": 6,
    "dmg": "1d8+2",
    "extra": {
     "Desviar": "3",
     "Alcance": "8 metros"
    }
   },
   {
    "atk": 8,
    "dmg": "1d10+2",
    "extra": {
     "Desviar": "4",
     "Alcance": "8 metros"
    }
   }
  ]
 },
 {
  "title": "Shuriken",
  "names": [
   "Shuriken"
  ],
  "rows": [
   {
    "atk": -1,
    "dmg": "",
    "extra": {
     "Salvación por veneno": "0",
     "Alcance": "5 metros"
    }
   },
   {
    "atk": 0,
    "dmg": "1d4",
    "extra": {
     "Salvación por veneno": "0",
     "Alcance": "5 metros"
    }
   },
   {
    "atk": 2,
    "dmg": "1d4",
    "extra": {
     "Salvación por veneno": "-1",
     "Alcance": "6 metros"
    }
   },
   {
    "atk": 4,
    "dmg": "1d6",
    "extra": {
     "Salvación por veneno": "-2",
     "Alcance": "8 metros"
    }
   },
   {
    "atk": 6,
    "dmg": "1d8",
    "extra": {
     "Salvación por veneno": "-3",
     "Alcance": "10 metros"
    }
   },
   {
    "atk": 8,
    "dmg": "1d10",
    "extra": {
     "Salvación por veneno": "-4",
     "Alcance": "12 metros"
    }
   }
  ]
 },
 {
  "title": "Tridente",
  "names": [
   "Tridente"
  ],
  "rows": [
   {
    "atk": 0,
    "dmg": "1d3",
    "extra": {
     "Alcance": "3 metros"
    }
   },
   {
    "atk": 0,
    "dmg": "1d6",
    "extra": {
     "Alcance": "3 metros"
    }
   },
   {
    "atk": 2,
    "dmg": "1d6+2",
    "extra": {
     "Ensartar": "4 DG",
     "Alcance": "3 metros"
    }
   },
   {
    "atk": 4,
    "dmg": "2d6",
    "extra": {
     "Ensartar": "7 DG",
     "Alcance": "5 metros"
    }
   },
   {
    "atk": 6,
    "dmg": "1d10+4",
    "extra": {
     "Ensartar": "9 DG",
     "Alcance": "7 metros"
    }
   },
   {
    "atk": 8,
    "dmg": "1d12+4",
    "extra": {
     "Ensartar": "14 DG",
     "Alcance": "10 metros"
    }
   }
  ]
 },
 {
  "title": "Tetsubo",
  "names": [
   "Tetsubo"
  ],
  "rows": [
   {
    "atk": 0,
    "dmg": "1d6",
    "extra": {}
   },
   {
    "atk": 0,
    "dmg": "1d8",
    "extra": {}
   },
   {
    "atk": 2,
    "dmg": "2d4",
    "extra": {
     "Bonificador a la armadura": "-1 contra 1"
    }
   },
   {
    "atk": 4,
    "dmg": "1d10+2",
    "extra": {
     "Bonificador a la armadura": "-2 contra 2"
    }
   },
   {
    "atk": 6,
    "dmg": "1d12+2",
    "extra": {
     "Bonificador a la armadura": "-3 contra 3"
    }
   },
   {
    "atk": 8,
    "dmg": "2d6+4",
    "extra": {
     "Bonificador a la armadura": "-4 contra 3"
    }
   }
  ]
 },
 {
  "title": "Red",
  "names": [
   "Red"
  ],
  "rows": [
   {
    "atk": 0,
    "dmg": "",
    "extra": {
     "Alcance": "6 metros"
    }
   },
   {
    "atk": 0,
    "dmg": "",
    "extra": {
     "Alcance": "6 metros"
    }
   },
   {
    "atk": 2,
    "dmg": "",
    "extra": {
     "Bonificador a la armadura": "-2 contra 1",
     "Salvación contra atrapar": "-1",
     "Alcance": "8 metros"
    }
   },
   {
    "atk": 4,
    "dmg": "",
    "extra": {
     "Bonificador a la armadura": "-4 contra 2",
     "Salvación contra atrapar": "-2",
     "Alcance": "10 metros"
    }
   },
   {
    "atk": 6,
    "dmg": "",
    "extra": {
     "Bonificador a la armadura": "-6 contra 3",
     "Salvación contra atrapar": "-4",
     "Alcance": "12 metros"
    }
   },
   {
    "atk": 8,
    "dmg": "",
    "extra": {
     "Bonificador a la armadura": "-8 contra 3",
     "Salvación contra atrapar": "-6",
     "Alcance": "14 metros"
    }
   }
  ]
 }
];

registraDatos({ MASTERY_TABLES });
