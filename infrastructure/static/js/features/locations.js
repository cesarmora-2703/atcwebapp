// ============================================
// MÓDULO DE UBICACIONES
// ============================================
// Maneja la cascada de selectores: País → Departamento → Ciudad
// Este módulo se carga en páginas que requieren selección de ubicaciones

/**
 * Clase para manejar la lógica de ubicaciones
 */
class LocationsManager {
    constructor() {
        this.countrySelect = document.getElementById('country');
        this.deptSelect = document.getElementById('department');
        this.citySelect = document.getElementById('city');
        this.locationsData = { departments: [], countries: [] };
    }

    /**
     * Inicializa el módulo de ubicaciones
     * Carga datos desde la API y configura event listeners
     */
    async init() {
        if (!this.countrySelect || !this.deptSelect || !this.citySelect) {
            console.warn('⚠️ Selectores de ubicación no encontrados en esta página');
            return;
        }

        await this.loadLocationsData();
        this.setupEventListeners();
    }

    /**
     * Carga datos de ubicaciones desde la API
     */
    async loadLocationsData() {
        try {
            const apiUrl = window.APP_CONFIG?.urls?.locations || '/customers/api/locations/';
            const response = await fetch(apiUrl);

            if (response.ok) {
                this.locationsData = await response.json();
                this.populateCountries();
                this.populateDepartments();
            } else {
                console.error('Error fetching locations');
            }
        } catch (error) {
            console.error('Error loading locations:', error);
        }
    }

    /**
     * Puebla el selector de países
     */
    populateCountries() {
        this.locationsData.countries.forEach(country => {
            const option = document.createElement('option');
            option.value = country.id;
            option.textContent = country.name;
            this.countrySelect.appendChild(option);
        });
    }

    /**
     * Puebla el selector de departamentos basado en el país seleccionado
     * @param {string|null} selectedId - ID del departamento a pre-seleccionar
     */
    populateDepartments(selectedId = null) {
        const countryId = this.countrySelect.value;
        this.deptSelect.innerHTML = '<option value="">Seleccione Departamento</option>';
        this.citySelect.innerHTML = '<option value="">Seleccione Ciudad</option>';
        this.citySelect.disabled = true;
        this.citySelect.classList.add('bg-gray-100', 'text-gray-500');

        if (countryId) {
            const filteredDepts = this.locationsData.departments.filter(
                d => d.country_id === countryId
            );

            filteredDepts.forEach(dept => {
                const option = document.createElement('option');
                option.value = dept.id;
                option.textContent = dept.name;

                if (selectedId && dept.id === parseInt(selectedId)) {
                    option.selected = true;
                }

                this.deptSelect.appendChild(option);
            });
        }
    }

    /**
     * Actualiza el selector de ciudades basado en el departamento seleccionado
     * @param {number} deptId - ID del departamento
     * @param {string|null} selectedCityId - ID de la ciudad a pre-seleccionar
     */
    updateCities(deptId, selectedCityId = null) {
        this.citySelect.innerHTML = '<option value="">Seleccione Ciudad</option>';
        this.citySelect.disabled = true;
        this.citySelect.classList.add('bg-gray-100', 'text-gray-500');

        if (deptId) {
            const dept = this.locationsData.departments.find(d => d.id === deptId);

            if (dept && dept.cities) {
                dept.cities.forEach(city => {
                    const option = document.createElement('option');
                    option.value = city.id;
                    option.textContent = city.name;

                    if (selectedCityId && city.id === parseInt(selectedCityId)) {
                        option.selected = true;
                    }

                    this.citySelect.appendChild(option);
                });

                this.citySelect.disabled = false;
                this.citySelect.classList.remove('bg-gray-100', 'text-gray-500');
            }
        }
    }

    /**
     * Configura los event listeners para los selectores
     */
    setupEventListeners() {
        // Evento cambio de País
        this.countrySelect.addEventListener('change', () => {
            this.populateDepartments();
        });

        // Evento cambio de Departamento
        this.deptSelect.addEventListener('change', (e) => {
            const deptId = parseInt(e.target.value);
            this.updateCities(deptId);
        });
    }

    /**
     * Pre-carga datos de ubicación (útil para formularios de edición)
     * @param {Object} data - Objeto con country_id, department_id, city_id
     */
    async preloadData(data) {
        if (data.country_id) {
            this.countrySelect.value = data.country_id;
            this.populateDepartments(data.department_id);

            if (data.department_id) {
                // Esperar un momento para que se pueblen los departamentos
                await new Promise(resolve => setTimeout(resolve, 100));
                this.deptSelect.value = data.department_id;
                this.updateCities(parseInt(data.department_id), data.city_id);
            }
        }
    }
}

// ============================================
// INICIALIZACIÓN
// ============================================

// Instancia global del manager
let locationsManager = null;

/**
 * Función de inicialización expuesta globalmente
 * Llamada desde app.js cuando el DOM está listo
 */
window.initLocations = async function () {
    locationsManager = new LocationsManager();
    await locationsManager.init();

    // Exponer el manager globalmente para uso en otros módulos
    window.locationsManager = locationsManager;

    if (window.APP_CONFIG?.debug) {
        console.log('✅ Locations module initialized');
    }
};
